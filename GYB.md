# GYB backup

## What the history showed

- The backup was scoped to a Gmail label, then retried with batch sizes `15`, `2`, and `1`; later attempts split the label search into date windows and ran a final catch-up sweep.
- The saved logs contain repeated Gmail API `403 rateLimitExceeded` / quota errors. The checked-in `data/gyb_paced.py` is GYB **1.97** with a `1.1s` pause before each API call; smaller batches and date windows were attempts to reduce pressure and make progress easier to monitor.
- GYB already retries temporary failures with backoff. Let a run finish, inspect its output, and use a final unsplit search to catch messages missed at date-window boundaries. Do not treat a partial count as a completed backup.

## Fresh setup

1. Install Docker Engine and the Compose plugin, then clone this repository. Ensure the repository files in this setup, including the staged scripts and configuration, have been committed before cloning elsewhere.
2. Set `EMAIL` in `docker-compose.yml` to the Gmail account. For another account, also update `primary_email` in `data/.notmuch-config` and `from` in `data/.config/aerc/accounts.conf`.
3. Keep the mounted data private: `mkdir -p data/data && chmod 700 data`. The OAuth client file and per-account GYB token are ignored by Git; do not force-add or share them.
4. Bootstrap the Google Cloud project:

   ```sh
   bash ./compose.sh run --rm gyb /app/gyb --action create-project
   ```

   - Open the links printed by GYB and authorize project creation.
   - Configure the OAuth consent screen as **External** for personal Gmail; add the Gmail account as a test user. Create a **Desktop app** OAuth client and enter its client ID and secret when prompted.
   - This creates `data/client_secrets.json`. If you already downloaded the Desktop app JSON instead, place it at that path; do not overwrite existing credentials without checking them. Restrict its permissions: `chmod 600 data/client_secrets.json`.

5. Authorize Gmail and count the intended search before downloading:

   ```sh
   bash ./compose.sh run --rm gyb /app/gyb --action count \
     --search 'label:YOUR_LABEL' --local-folder /config/data
   ```

   - Choose the required permissions and open the authorization link printed by GYB. If it does not work in the laptop browser, try opening it on your mobile phone instead.
   - If the browser cannot reach the local redirect **after** you allow access, copy the complete URL from its address bar and paste it at GYB's `Enter verification code or browser URL` prompt. Treat this URL as a secret.
   - Successful authorization saves the account token as `data/<email>.cfg`; keep it private. OAuth apps in testing may require reauthorization after seven days.

6. Start the Notmuch/aerc container before indexing or viewing mail:

   ```sh
   bash ./compose.sh up -d notmuch
   docker exec notmuch-indexer sh -c 'command -v notmuch && command -v aerc && command -v python3'
   ```

   The container installs packages at startup; if the check fails, wait and retry. Inspect `docker logs notmuch-indexer` if it remains unsuccessful.

### What was tried

- History records two `create-project` attempts, then placing `client_secrets.json` in `data/` and restricting its permissions. A subsequent count was tried once with `--no-browser`, then twice without it, followed by a backup.
- The final recorded count attempt used `--action count --search 'label:archive-pre-2017'` **without** `--no-browser`; the checked-in GYB 1.97 parser does not provide that option. History records commands, not their output, so it cannot establish which individual attempt completed authorization.
- The command above uses the current Compose one-off wrapper and `/config/data`; the historical command used the running `gyb-initial` container and `/config/archive-pre-2017`.

## Back up and refresh the local index

- For the initial full backup plus indexing and label import, run:

  ```sh
  ./mail.sh sync
  ```

- For a label-scoped backup, run GYB with the same search used by `count`, then refresh Notmuch and import GYB labels:

  ```sh
  bash ./compose.sh run --rm gyb /app/gyb --action backup \
    --search 'label:YOUR_LABEL' --local-folder /config/data \
    --batch-size 1 --memory-limit 2048
  ./mail.sh notmuch new
  docker exec -u "$(id -u):$(id -g)" -e HOME=/config notmuch-indexer \
    sh -c 'python3 /config/import_labels.py | notmuch tag --batch'
  ```

- If quota errors continue, wait for GYB's retries and reduce the scope with non-overlapping date ranges; finish with the unsplit label search. `--fast-incremental` skips refreshing labels/flags for messages already backed up, so use it only when that tradeoff is acceptable.
- Check the GYB output for completion and errors. Compare the scoped Gmail count with the backup only when the local database contains the same scope; a count alone does not prove every message is readable or backed up.

## Files and recovery

| Path | Creation or update |
|---|---|
| `data/client_secrets.json`, `data/<email>.cfg` | Project setup and Gmail authorization; reauthorize if needed. |
| `data/data/` | GYB writes `.eml` files and `msg-db.sqlite`; Notmuch writes `.notmuch/` on indexing. Re-running backup and indexing updates them. |
| `data/.local/` | aerc state and optional tag dumps; created as needed. |
| `data/.last-run`, `data/lastcheck.txt`, logs and archives | Runtime/job state or optional outputs; not prerequisites for a fresh setup. |

- Git ignores these paths, but **Git is not a backup**. With backup and indexing stopped, make a private, separate copy of `data/data/` including `msg-db.sqlite` and a [Notmuch tag dump](NOTMUCH.md#back-up-and-restore-tags). Protect OAuth files separately if retaining them.
- To recover, restore the saved `data/data/` with its original structure, ensure the invoking user can read and write it, start the Notmuch container, run `./mail.sh notmuch new`, and restore the tag dump. Run a GYB backup later to catch up with Gmail. Mail no longer in Gmail cannot be regenerated from Gmail.
- `data/oauth2service.json` is only needed for a Google Workspace service-account setup; it is not generated by the personal Gmail steps above.

## Version note

- `data/gyb_paced.py` is a modified GYB 1.97 source file mounted over the image's GYB code. Compose pins `awbn/gyb:1.97` to keep the runtime and override aligned; upgrade them together, not independently.
- Current upstream GYB 2 uses different command syntax. See the [GYB 1.x migration guide](https://github.com/GAM-team/got-your-back/blob/main/docs/migrating.md) before upgrading.

## References

- [GYB container usage](https://github.com/awbn/docker-gyb)
- [GYB documentation](https://github.com/GAM-team/got-your-back/wiki)
- [Gmail API rate-limit errors and backoff](https://developers.google.com/workspace/gmail/api/guides/handle-errors)
