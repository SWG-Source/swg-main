#!/bin/bash
# Use the PostgreSQL project and its private environment file for every command.
set -euo pipefail
caller=$PWD
cd "$(dirname "$0")"
umask 077
envfile=.env.postgresql
# Keep another checkout's exported project name and passwords from overriding
# this project's settings in --env-file.
unset COMPOSE_PROJECT_NAME SWG_PG_ADMIN_PASSWORD SWG_PG_PASSWORD
if [[ ! -e $envfile ]]; then
    case "${1:-}" in
        install|prepare|accounts-init) ;;
        *) echo "Run install, prepare or create $envfile from .env.postgresql.example first." >&2; exit 1 ;;
    esac
    tmp=$(mktemp "$envfile.XXXXXXXX")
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
accounts=.env.postgresql.accounts
if [[ ${1:-} == accounts-init ]]; then
    [[ ! -e $accounts ]] || { echo "$accounts already exists. Keeping the original credentials." >&2; exit 1; }
    tmp=$(mktemp "$accounts.XXXXXXXX")
    trap 'rm -f "$tmp"' EXIT
    {
        cat <<'SETTINGS'
# Private single-host settings. Set the scheme to match the game database.
SWG_ACCOUNT_GALAXY=swg
SWG_STATION_SCHEME=gcc32
IDENTITY_ADMIN=operator
# Unverified development logins must be enabled separately.
ALLOW_PASSTHROUGH_PROVISIONING=false
API_PORT=5187
ADMIN_PORT=5188
AUDIT_PORT=5189
IDENTITY_PORT=8180
SETTINGS
        for key in DB_PASSWORD API_PASSWORD GAME_KEY IMPORT_KEY DISCOVERY_KEY \
            AUDIT_WRITE_KEY AUDIT_READ_KEY AUDIT_DB_PASSWORD AUDIT_API_PASSWORD \
            IDENTITY_DB_PASSWORD IDENTITY_ADMIN_PASSWORD OIDC_CLIENT_SECRET \
            OWNERSHIP_KEY DISCIPLINE_KEY ENTITLEMENT_KEY; do
            value=$(openssl rand -hex 32)
            printf '%s=%s\n' "$key" "$value"
        done
    } > "$tmp"
    ln "$tmp" "$accounts"
    echo "Created $accounts. Review the settings before enabling accounts in $envfile."
    exit 0
fi
compose=(docker compose --env-file "$envfile" -f docker-compose.postgresql.yml)
account_mode=$(sed -n 's/^SWG_ACCOUNTS_ENABLED=//p' "$envfile" | tr -d '\r')
if grep -Eq '^[[:space:]]*(export[[:space:]]+)?SWG_ACCOUNTS_ENABLED([[:space:]]|=|$)' "$envfile" &&
   [[ $account_mode != true && $account_mode != false ]]; then
    echo "Use exactly SWG_ACCOUNTS_ENABLED=true or SWG_ACCOUNTS_ENABLED=false." >&2
    exit 1
fi
case "$account_mode" in
    true)
        [[ -s $accounts ]] || { echo "Run postgresql.sh accounts-init first." >&2; exit 1; }
        # A shell left over from another deployment must not replace generated credentials.
        unset DB_PASSWORD API_PASSWORD GAME_KEY IMPORT_KEY DISCOVERY_KEY AUDIT_WRITE_KEY AUDIT_READ_KEY
        unset AUDIT_DB_PASSWORD AUDIT_API_PASSWORD IDENTITY_DB_PASSWORD IDENTITY_ADMIN_PASSWORD OIDC_CLIENT_SECRET OWNERSHIP_KEY DISCIPLINE_KEY ENTITLEMENT_KEY
        unset SWG_ACCOUNT_GALAXY SWG_STATION_SCHEME IDENTITY_ADMIN ALLOW_PASSTHROUGH_PROVISIONING
        unset API_PORT ADMIN_PORT AUDIT_PORT IDENTITY_PORT
        compose=(docker compose --env-file "$envfile" --env-file "$accounts" -f docker-compose.accounts.yml)
        ;;
    false|'') ;;
    *) echo "Expected one SWG_ACCOUNTS_ENABLED=true or false setting." >&2; exit 1 ;;
esac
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
        if [[ $account_mode == true ]]; then
            [[ -f ../src/engine/server/application/ConnectionServer/src/shared/AccountServiceConfig.h ]] ||
                { echo "Use the matching account-aware src revision." >&2; exit 1; }
            "${compose[@]}" build --pull migrate audit-api admin
        fi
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
        if [[ $account_mode == true ]]; then
            "${compose[@]}" up -d admin swg
        else
            "${compose[@]}" up -d swg
        fi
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
