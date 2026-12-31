#!/bin/bash
# PostgreSQL creation is an explicit, one-time operation. Boot requires an existing world.
set -euo pipefail
cd /swg-main

: "${SWG_PUBLIC_IP:?Set SWG_PUBLIC_IP to the address game clients connect to}"
backend=${SWG_DATABASE:-ORACLE}
SELF_IP=$(hostname -i | awk '{print $1}')
database_args=()
chat_db=chat/var/stationapi/stationchat.db

check_chat() {
    # The Oracle image ships a SQLite CLI predating the -readonly option.
    [[ -s "$1" && $(sqlite3 "file:$1?mode=ro" 'pragma quick_check;') == ok &&
       $(sqlite3 "file:$1?mode=ro" "select count(*) from sqlite_master where type='table' and name in ('avatar','room','persistent_message');") == 3 ]] ||
        { echo "Missing or invalid Station Chat database. Restore the chat volume before starting." >&2; exit 1; }
}

if [[ ${1:-} == restore-chat ]]; then
    [[ ! -e $chat_db ]] || { echo "Refusing to overwrite an existing Station Chat database." >&2; exit 1; }
    tmp=$(mktemp "$chat_db.XXXXXXXX")
    trap 'rm -f "$tmp"' EXIT
    cat > "$tmp"
    check_chat "$tmp"
    ln "$tmp" "$chat_db"
    echo "Restored Station Chat."
    exit 0
fi
if [[ ${SWG_REQUIRE_CHAT:-0} == 1 ]]; then check_chat "$chat_db"; fi

sql() { printf 'whenever sqlerror exit failure rollback\nwhenever oserror exit failure rollback\nset heading off feedback off pagesize 0\n%s\nexit success commit\n' "$1" | sqlplus -s -L "$DB"; }

echo "Waiting for the database..."
case "$backend" in
    POSTGRESQL)
        : "${PGPASSWORD:?Set the PostgreSQL game role password}"
        : "${PGHOST:?Set the PostgreSQL host}" "${PGDATABASE:?Set the PostgreSQL database}" "${PGUSER:?Set the PostgreSQL role}"
        pg_isready -q -t 10 || { echo "PostgreSQL is not ready"; exit 1; }
        export SWG_ADDRESS="$SELF_IP"
        database_args=(-Ddb_backend=POSTGRESQL "-Dpg_major=${SWG_PG_MAJOR:-0}" "-Ddbip=$PGHOST" "-Dpg_port=${PGPORT:-5432}"
            "-Ddb_service=$PGDATABASE" "-Ddb_username=$PGUSER" -Ddb_password=@libpq
            "-Dcluster_name=${SWG_CLUSTER:-swg}")
        case "${1:-start}" in
            initialize)
                [[ ! -e $chat_db ]] || { echo "Chat already exists. Check your volumes before installing." >&2; exit 1; }
                empty=$(psql -XwqAt -v ON_ERROR_STOP=1 -c "select to_regclass('public.version_number') is null") ||
                    { echo "Cannot check the game database. Verify the game role and database initialization." >&2; exit 1; }
                [[ $empty == t ]] ||
                    { echo "A world already exists. Use the update command." >&2; exit 1; }
                tmp=$(mktemp "$chat_db.XXXXXXXX")
                trap 'rm -f "$tmp"' EXIT
                install -m 0600 /config-templates/stationchat.db "$tmp"
                check_chat "$tmp"
                bash src/game/server/database/postgresql/manage.sh initialize build/templates.sql
                ln "$tmp" "$chat_db"
                exit 0 ;;
            update)
                check_chat "$chat_db"
                bash src/game/server/database/postgresql/manage.sh check
                ant -q "${database_args[@]}" label_station_id_scheme
                bash src/game/server/database/postgresql/manage.sh update build/templates.sql
                exit 0 ;;
            start) ;;
            *) echo "Expected initialize, update, restore-chat or start" >&2; exit 2 ;;
        esac
        check_chat "$chat_db"
        # Ant replaces HOSTIP and CLUSTERNAME in place. Restore the image's
        # templates before each start in case the container acquired a new IP.
        if [[ -d /config-templates ]]; then
            cp /config-templates/*.cfg exe/linux/
        fi
        ;;
    ORACLE)
        DB="swg/swg@oracle/FREEPDB1"
        for attempt in {1..60}; do
            if sql "select 1 from dual;" | grep -q 1; then break; fi
            sleep 5
        done
        sql "select 1 from dual;" | grep -q 1 || { echo "Oracle unavailable" >&2; exit 1; }
        ;;
    *) echo "Unsupported SWG_DATABASE value: $backend" >&2; exit 1 ;;
esac

# Internal addresses (TaskManager, Central, Login) use this container's IP.
ant -q -Dfirstrun=true -DADDR4="$SELF_IP" "${database_args[@]}" update_configs

# Clients are told to connect to SWG_PUBLIC_IP.
cfg=exe/linux/localOptions.cfg
grep -q '^altPublicBindAddress=' "$cfg" \
    && sed -i "s/^altPublicBindAddress=.*/altPublicBindAddress=$SWG_PUBLIC_IP/" "$cfg" \
    || sed -i "s/^\[ConnectionServer\]\r\?$/&\naltPublicBindAddress=$SWG_PUBLIC_IP/" "$cfg"

if [[ "$backend" == POSTGRESQL ]]; then
    ant -DADDR4="$SELF_IP" "${database_args[@]}" postgres_boot
else
    tables=$(sql "select count(*) from user_tables where table_name='CLUSTER_LIST';" | tr -d '[:space:]')
    if [[ "$tables" == 0 ]]; then
        if [[ ${SWG_REQUIRE_CHAT:-0} == 1 ]]; then
            echo "Expected the original Oracle world. Check the project and oradata volume." >&2
            exit 1
        fi
        echo "Empty database: creating schema, cluster and templates."
        ant -Dfirstrun=true -DADDR4="$SELF_IP" create_database
        (cd build && sqlplus -s "$DB" @templates.sql < /dev/null)
    fi

    # Bring the database up to this build's version. Safe to repeat: updates
    # that are already applied are skipped.
    ant update_database

    sql "update cluster_list set address='$SELF_IP' where name='swg';"
fi

# Keep standalone and existing external authentication configurations untouched.
if [[ ${SWG_QUIC_ENABLED:-false} != false && ${SWG_ACCOUNTS_ENABLED:-false} != true ]]; then
    echo "QUIC requires explicit account integration." >&2
    exit 1
fi
if [[ ${SWG_ACCOUNTS_ENABLED:-false} == true ]]; then
    [[ $backend == POSTGRESQL && ${SWG_ACCOUNT_GALAXY:-} =~ ^[a-z0-9_-]{1,64}$ &&
       ${SWG_ACCOUNT_GAME_KEY:-} =~ ^[a-fA-F0-9]{64}$ ]] ||
        { echo "Invalid account deployment settings." >&2; exit 1; }
    for server in LoginServer ConnectionServer; do
        grep -aq 'AccountService' "build/bin/$server" ||
            { echo "$server lacks AccountService support. Rebuild from the matching source." >&2; exit 1; }
    done
    cfg=exe/linux/servercommon.cfg
    if grep -Eq '^[[:space:]]*\[AccountService\]' "$cfg"; then
        echo "Refusing a duplicate AccountService section." >&2
        exit 1
    fi
    chmod 600 "$cfg"
    endpoint=http://accounts-api:8080
    tls=()
    case "${SWG_QUIC_ENABLED:-false}" in
        true)
            [[ ${SWG_QUIC_LOGIN_KEY:-} =~ ^[A-F0-9]{64}$ && ${SWG_QUIC_WORLD_KEY:-} =~ ^[A-F0-9]{64}$ &&
               $SWG_QUIC_LOGIN_KEY != "$SWG_QUIC_WORLD_KEY" && $SWG_QUIC_LOGIN_KEY != "$SWG_ACCOUNT_GAME_KEY" &&
               $SWG_QUIC_WORLD_KEY != "$SWG_ACCOUNT_GAME_KEY" ]] ||
                { echo "QUIC requires independent listener credentials." >&2; exit 1; }
            for file in ca.crt current/server.crt current/server.key revision; do
                test -s "/run/swg-game/$file" || { echo "Missing QUIC certificate material." >&2; exit 1; }
            done
            endpoint=https://accounts-api:8443
            tls=(--cacert /run/swg-game/ca.crt)
            ;;
        false) ;;
        *) echo "Unknown QUIC setting." >&2; exit 1 ;;
    esac
    printf '\n[AccountService]\nenabled=true\nendpoint=%s\ngalaxy=%s\napiKey=%s\n' \
        "$endpoint" "$SWG_ACCOUNT_GALAXY" "$SWG_ACCOUNT_GAME_KEY" >> "$cfg"
    if [[ ${SWG_QUIC_ENABLED:-false} == true ]]; then
        cat >> "$cfg" <<SETTINGS
authenticationMode=required
quicLoginKey=$SWG_QUIC_LOGIN_KEY
quicWorldKey=$SWG_QUIC_WORLD_KEY
quicAuthority=/run/swg-game/ca.crt
quicCertificate=/run/swg-game/current/server.crt
quicPrivateKey=/run/swg-game/current/server.key
SETTINGS
        unset SWG_QUIC_LOGIN_KEY SWG_QUIC_WORLD_KEY
    fi
    unset SWG_ACCOUNT_GAME_KEY
    curl --noproxy '*' -fsS --max-time 4 --retry 20 --retry-all-errors --retry-delay 3 \
        "${tls[@]}" "$endpoint/health/ready" -o /dev/null ||
        { echo "Account API unavailable. Refusing unmanaged startup." >&2; exit 1; }
elif [[ ${SWG_ACCOUNTS_ENABLED:-false} != false ]]; then
    echo "Expected SWG_ACCOUNTS_ENABLED=true or false." >&2
    exit 1
fi

# Chat server (stationapi).
if [[ "$backend" == ORACLE && ! -s chat/var/stationapi/stationchat.db ]]; then
    mkdir -p chat/var/stationapi
    sqlite3 chat/var/stationapi/stationchat.db < chat/init_database.sql
fi
(cd chat && ./stationchat > /var/log/stationchat.log 2>&1 &)

ant create_symlinks
cd exe/linux
rm -f .shutdown
./bin/LoginServer -- @servercommon.cfg &
login=$!
sleep 4
./bin/TaskManager -- @servercommon.cfg &
taskmanager=$!

# "docker compose stop" sends SIGTERM. Shut the cluster down the normal way so
# it saves: CentralServer checks for a .shutdown file (every 30 seconds), warns
# players, runs a final database save, then has TaskManager stop every server.
# If that takes longer than SWG_STOP_TIMEOUT seconds, the remaining servers are
# killed. Keep stop_grace_period in docker-compose.yml longer than this.
stop_timeout=${SWG_STOP_TIMEOUT:-240}
stop_requested=
exit_status=0
on_stop() {
    [ -n "$stop_requested" ] && return
    stop_requested=$SECONDS
    echo "Stop requested: saving and shutting down the cluster (up to ${stop_timeout}s)..."
    echo 1 > .shutdown
}
trap on_stop TERM INT

# Until a stop is requested, sleep in wait (a trapped signal interrupts it).
# After that, poll each second so the timeout can fire.
while kill -0 "$taskmanager" 2>/dev/null; do
    if [ -z "$stop_requested" ]; then
        wait "$taskmanager" 2>/dev/null || true
        continue
    fi
    # CentralServer finishes the save and stops the servers, but TaskManager
    # itself stays up. Once every server process is gone, the shutdown is done.
    if ! pgrep -f 'bin/(CentralServer|SwgDatabaseServer|SwgGameServer|PlanetServer|ConnectionServer)' >/dev/null; then
        echo "Cluster saved and stopped after $((SECONDS - stop_requested))s."
        kill "$taskmanager" 2>/dev/null || true
        break
    fi
    if [ $((SECONDS - stop_requested)) -ge "$stop_timeout" ]; then
        echo "Shutdown timed out after ${stop_timeout}s. Check the last database save before updating." >&2
        exit_status=1
        pkill -9 -f 'bin/(TaskManager|CentralServer|SwgGameServer|SwgDatabaseServer|PlanetServer|ConnectionServer|ChatServer|CommoditiesServer|LogServer|TransferServer|MetricsServer|CustomerServiceServer)' || true
        break
    fi
    sleep 1
done

kill "$login" 2>/dev/null || true
pkill stationchat 2>/dev/null || true
wait 2>/dev/null || true
exit "$exit_status"
