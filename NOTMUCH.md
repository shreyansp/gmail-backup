# Notmuch

## How this repo uses it

- GYB saves one `.eml` message per file under `data/data`; Notmuch indexes that tree and stores its database alongside it.
- `data/.notmuch-config` points to `/config/data`. `data/import_labels.py` reads GYB's `msg-db.sqlite` and translates Gmail labels into Notmuch tags.
- Notmuch stores the search index and tags, not the message content. Keep a tag dump if the tags matter independently of GYB's label database.

## Commands

| Task | Command |
|---|---|
| Initial scan or discover new mail | `./mail.sh notmuch new` |
| Search | `./mail.sh notmuch search 'tag:inbox'` |
| Review available tags | `./mail.sh notmuch dump` |
| Backup tags to a text file | `./mail.sh notmuch dump > notmuch-tags.txt` |

`./mail.sh sync` runs GYB, `notmuch new`, then imports Gmail labels as tags. Run it from the repository root.

## References

- [Notmuch getting started](https://notmuchmail.org/getting-started/)
- [Notmuch manual](https://notmuchmail.org/doc/latest/)
