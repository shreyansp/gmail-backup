#!/usr/bin/env bash
set -e

UID_GID="$(id -u):$(id -g)"

case "${1:-}" in
  aerc)
    docker exec -it -u "$UID_GID" -e HOME=/config notmuch-indexer aerc -I -C /config/.config/aerc/aerc.conf -A /config/.config/aerc/accounts.conf
    ;;
  notmuch)
    shift
    docker exec -it -u "$UID_GID" -e HOME=/config notmuch-indexer notmuch "$@"
    ;;
  sync)
    echo "1. Running incremental GYB backup..."
    bash ./compose.sh run --rm gyb /app/gyb --action backup --local-folder /config/data
    echo "2. Indexing new emails with notmuch..."
    docker exec -u "$UID_GID" -e HOME=/config notmuch-indexer notmuch new
    echo "3. Syncing Gmail labels..."
    docker exec -u "$UID_GID" -e HOME=/config notmuch-indexer python3 /config/import_labels.py | docker exec -i -u "$UID_GID" -e HOME=/config notmuch-indexer notmuch tag --batch
    echo "Done!"
    ;;
  *)
    echo "Usage: ./mail.sh {aerc | notmuch <args> | sync}"
    exit 1
    ;;
esac
