# aerc

## How this repo uses it

- aerc is the terminal mail client; its account uses Notmuch as the local backend (`source = notmuch://`).
- Account and UI settings live in `data/.config/aerc/`; named virtual folders in `queries.conf` are Notmuch queries/tags.
- Update the account's `from` identity when using another mailbox. Configure outgoing SMTP credentials only if sending mail; do not put passwords directly in tracked config.
- `queries.conf` is a static, tracked list: add or adjust queries for new labels. The supplied `All Mail` query starts at 2004; change it if older mail should be visible there.
- aerc's save path is `/config/downloads` (`data/downloads` on the host), which is **not ignored**. Keep downloaded mail and attachments out of Git; check `git status` before staging.

## Start

From the repository root:

```sh
./mail.sh aerc
```

Start the container and run `./mail.sh sync` first, as described in [GYB setup](GYB.md#fresh-setup). In aerc, open the named folders from `queries.conf`; searches and folder definitions use Notmuch query syntax. aerc's local state under `data/.local/` is created as needed and ignored by Git.

## References

- [aerc Notmuch guide](https://aerc-docs.com/guides/notmuch/)
- [aerc Notmuch backend reference](https://aerc-docs.com/reference/aerc-notmuch.5/)
