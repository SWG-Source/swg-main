#!/bin/bash
# Keep the 19 credentials and volumes separate from Oracle and PostgreSQL 16.
set -euo pipefail
caller=$PWD
cd "$(dirname "$0")"
umask 077
envfile=.env.postgresql19
# Compose gives exported shell variables priority over --env-file. An old
# project's credentials must never silently replace the two saved passwords.
unset SWG_PG_ADMIN_PASSWORD SWG_PG_PASSWORD
if [[ ! -e $envfile ]]; then
    case "${1:-}" in
        install|prepare) ;;
        *) echo "Run install, prepare or create $envfile from .env.postgresql.example first." >&2; exit 1 ;;
    esac
    tmp=$(mktemp .env.postgresql19.XXXXXXXX)
    trap 'rm -f "$tmp"' EXIT
    while IFS= read -r line; do
        case "$line" in
            SWG_PG_ADMIN_PASSWORD=*|SWG_PG_PASSWORD=*)
                value=$(openssl rand -hex 32)
                printf '%s=%s\n' "${line%%=*}" "$value" ;;
            *) printf '%s\n' "$line" ;;
        esac
    done < .env.postgresql.example > "$tmp"
    ln "$tmp" "$envfile"
    rm "$tmp"
    trap - EXIT
fi
compose=(docker compose --env-file "$envfile" -p swg-postgresql19 -f docker-compose.postgresql19.yml)
require_stopped() {
    local running
    running=$("${compose[@]}" ps --status running -q swg)
    [[ -z $running ]] || { echo "The game is running. Stop it before this operation." >&2; exit 1; }
}
case "${1:-}" in
    install|prepare|update)
        if [[ $1 != update ]]; then require_stopped; fi
        # A plain clone needs the matching source and data. Never reset an
        # initialized submodule or include rendered native configs in an image.
        missing=()
        for repo in src dsrc stationapi serverdata; do
            [[ -e ../$repo/.git ]] || missing+=("$repo")
        done
        if (( ${#missing[@]} )); then
            git -C .. submodule update --init --recursive -- "${missing[@]}"
        fi
        [[ -f ../src/game/server/database/postgresql/manage.sh ]] ||
            { echo "Select the matching PostgreSQL source checkout." >&2; exit 1; }
        "${compose[@]}" build --pull swg
        if [[ $1 == update ]]; then
            running=$("${compose[@]}" ps --status running -q swg)
            "${compose[@]}" stop swg
            if [[ -n $running && $(docker inspect --format '{{.State.ExitCode}}' "$running") != 0 ]]; then
                echo "Game did not shut down cleanly. Check the last save before updating." >&2
                exit 1
            fi
        fi
        "${compose[@]}" up -d --wait postgres
        case "$1" in
            prepare) echo "Database service ready. No game schema or chat has been created."; exit 0 ;;
            install) mode=initialize ;;
            update) mode=update ;;
        esac
        "${compose[@]}" run --rm --no-deps -T swg bash /entrypoint.sh "$mode"
        "${compose[@]}" up -d swg
        ;;
    restore-chat)
        require_stopped
        backup=${2:-}
        [[ $backup == /* ]] || backup="$caller/$backup"
        [[ -f $backup && -s $backup ]] || { echo "Supply a stopped Station Chat SQLite backup." >&2; exit 1; }
        "${compose[@]}" run --rm --no-deps -T swg bash /entrypoint.sh restore-chat < "$backup"
        ;;
    *) exec "${compose[@]}" "$@" ;;
esac
