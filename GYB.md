# GYB backup

## What the history showed

- The backup was scoped to a Gmail label, then retried with batch sizes `15`, `2`, and `1`; later attempts split the label search into date windows and ran a final catch-up sweep.
- The saved logs contain repeated Gmail API `403 rateLimitExceeded` / quota errors. The checked-in `data/gyb_paced.py` is GYB **1.97** with a `1.1s` pause before each API call; smaller batches and date windows were attempts to reduce pressure and make progress easier to monitor.
- GYB already retries temporary failures with backoff. Let a run finish, inspect its output, and use a final unsplit search to catch messages missed at date-window boundaries. Do not treat a partial count as a completed backup.

## Fresh setup

1. Install Docker Engine and the Compose plugin, then clone this repository.
2. Set `EMAIL` in `docker-compose.yml` to the Gmail account. For another account, also update `primary_email` in `data/.notmuch-config` and `from` in `data/.config/aerc/accounts.conf`.
3. Keep the mounted data private: `mkdir -p data/data && chmod 700 data`. The OAuth client file and per-account GYB token are ignored by Git; do not force-add or share them.
4. Bootstrap GYB and complete the Google OAuth prompts:

   ```sh
   bash ./compose.sh run --rm gyb /app/gyb --action create-project
   ```

5. Estimate or count the intended Gmail search before downloading:

   ```sh
   bash ./compose.sh run --rm gyb /app/gyb --action count \
     --search 'label:YOUR_LABEL' --local-folder /config/data
   ```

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

## Version note

- `data/gyb_paced.py` is a modified GYB 1.97 source file mounted over the image's GYB code. Compose pins `awbn/gyb:1.97` to keep the runtime and override aligned; upgrade them together, not independently.
- Current upstream GYB 2 uses different command syntax. See the [GYB 1.x migration guide](https://github.com/GAM-team/got-your-back/blob/main/docs/migrating.md) before upgrading.

## References

- [GYB container usage](https://github.com/awbn/docker-gyb)
- [GYB documentation](https://github.com/GAM-team/got-your-back/wiki)
- [Gmail API rate-limit errors and backoff](https://developers.google.com/workspace/gmail/api/guides/handle-errors)
