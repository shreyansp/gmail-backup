#!/bin/sh
# Pass the invoking host account's numeric IDs to Docker Compose.
PUID="$(id -u)" PGID="$(id -g)" exec docker compose "$@"
