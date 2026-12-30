# aerc

## How this repo uses it

- aerc is the terminal mail client; its account uses Notmuch as the local backend (`source = notmuch://`).
- Account and UI settings live in `data/.config/aerc/`; named virtual folders in `queries.conf` are Notmuch queries/tags.
- Update the account's `from` identity when using another mailbox. Configure outgoing SMTP credentials only if sending mail; do not put passwords directly in tracked config.

## Start

From the repository root:

```sh
./mail.sh aerc
```

Run `./mail.sh sync` first to back up, index, and import the latest Gmail labels. In aerc, open the named folders from `queries.conf`; searches and folder definitions use Notmuch query syntax.

## References

- [aerc Notmuch guide](https://aerc-docs.com/guides/notmuch/)
- [aerc Notmuch backend reference](https://aerc-docs.com/reference/aerc-notmuch.5/)
