# Notmuch

## How this repo uses it

- GYB saves one `.eml` message per file under `data/data`; Notmuch indexes that tree and stores its database alongside it.
- `data/.notmuch-config` points to `/config/data`. `data/import_labels.py` reads GYB's `msg-db.sqlite` and translates Gmail labels into Notmuch tags.
- Notmuch stores the search index and tags, not the message content. Keep a tag dump if the tags matter independently of GYB's label database.

## Commands

Start the Notmuch container as described in [GYB setup](GYB.md#fresh-setup); wait until its package check succeeds.

| Task | Command |
|---|---|
| Initial scan or discover new mail | `./mail.sh notmuch new` |
| Search | `./mail.sh notmuch search 'tag:inbox'` |
| List tags | `./mail.sh notmuch search --output=tags '*'` |

`./mail.sh sync` runs GYB, `notmuch new`, then imports Gmail labels as tags. Run it from the repository root.

- The importer updates `inbox` and `unread`, and adds other Gmail labels as tags; it does **not** remove most tags when Gmail labels are removed. Review stale tags and remove them manually if needed.
- `mail.sh sync` does not use `pipefail`, so an importer failure may not make the overall command fail. Check its output for errors.

## Back up and restore tags

The tag dump contains mail metadata. Store it privately, outside Git, and copy it to separate backup storage with `data/data/`:

```sh
mkdir -p data/.local
chmod 700 data/.local
(umask 077; docker exec -u "$(id -u):$(id -g)" -e HOME=/config notmuch-indexer notmuch dump > data/.local/notmuch-tags.txt)
```

After restoring the message files and running `./mail.sh notmuch new`, restore the dump:

```sh
docker exec -i -u "$(id -u):$(id -g)" -e HOME=/config notmuch-indexer notmuch restore < data/.local/notmuch-tags.txt
```

Restore tags after importing Gmail labels if the saved local tags should take precedence. A later label import can change `inbox` and `unread` again.

## References

- [Notmuch getting started](https://notmuchmail.org/getting-started/)
- [Notmuch manual](https://notmuchmail.org/doc/latest/)
