#!/bin/bash
# The source build uses explicit initialization. Only the standalone image can
# initialize from the pending marker written by its offline setup service.
set -euo pipefail
cd /swg-main

: "${SWG_PUBLIC_IP:?Set SWG_PUBLIC_IP to the address game clients connect to}"
backend=${SWG_DATABASE:-ORACLE}
SELF_IP=$(hostname -i | awk '{print $1}')
database_args=()
chat_db=chat/var/stationapi/stationchat.db
mode=${1:-start}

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

update_world() {
    bash src/game/server/database/postgresql/manage.sh check
    ant -q "${database_args[@]}" label_station_id_scheme
    bash src/game/server/database/postgresql/manage.sh update build/templates.sql
}

start_prebuilt() {
    local marker=${chat_db%/*}/.release installed revision
    installed=$(cat "$marker")
    revision=$(cat /etc/swg/revision)
    check_chat "$chat_db"
    if [[ $installed == pending ]]; then
        # initialize is transactional. If interrupted after commit, verify the
        # existing world on retry instead of attempting to create another one.
        local fresh
        fresh=$(psql -XwqAt -v ON_ERROR_STOP=1 -c "select to_regclass('public.version_number') is null")
        if [[ $fresh == t ]]; then
            echo "Creating the SWG world and loading compiled templates."
            bash src/game/server/database/postgresql/manage.sh initialize build/templates.sql
        else
            bash src/game/server/database/postgresql/manage.sh check
        fi
    elif [[ ! $installed =~ ^[0-9a-f]{40}$ ]]; then
        echo "Invalid SWG release marker. Check the game volume." >&2
        exit 1
    elif [[ $installed != "$revision" ]]; then
        echo "Updating the existing SWG world for $revision."
        update_world
    else
        # A bare return would propagate the failed comparison under set -e.
        echo "Starting the saved SWG world."
        return 0
    fi
    printf '%s\n' "$revision" > "$marker.new"
    mv "$marker.new" "$marker"
}

echo "Waiting for the database..."
case "$backend" in
    POSTGRESQL)
        [[ -n ${PGPASSWORD:-} || -s ${PGPASSFILE:-} ]] || { echo "Missing PostgreSQL game credentials." >&2; exit 1; }
        : "${PGHOST:?Set the PostgreSQL host}" "${PGDATABASE:?Set the PostgreSQL database}" "${PGUSER:?Set the PostgreSQL role}"
        pg_isready -q -t 10 || { echo "PostgreSQL is not ready"; exit 1; }
        export SWG_ADDRESS="$SELF_IP"
        database_args=(-Ddb_backend=POSTGRESQL "-Dpg_major=${SWG_PG_MAJOR:-0}" "-Ddbip=$PGHOST" "-Dpg_port=${PGPORT:-5432}"
            "-Ddb_service=$PGDATABASE" "-Ddb_username=$PGUSER" -Ddb_password=@libpq
            "-Dcluster_name=${SWG_CLUSTER:-swg}")
        case "$mode" in
            initialize)
                [[ ! -e $chat_db ]] || { echo "Chat already exists. Check your volumes before installing." >&2; exit 1; }
                [[ $(psql -XwqAt -v ON_ERROR_STOP=1 -c "select to_regclass('public.version_number') is null") == t ]] ||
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
                update_world
                exit 0 ;;
            prebuilt)
                python3 -B /prepare.py configure
                start_prebuilt ;;
            start)
                check_chat "$chat_db"
                # Ant substitutes HOSTIP and CLUSTERNAME in place. Start
                # with clean templates if the container acquired a new IP.
                if [[ -d /config-templates ]]; then cp /config-templates/*.cfg exe/linux/; fi ;;
            *) echo "Expected initialize, update, restore-chat, prebuilt or start" >&2; exit 2 ;;
        esac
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

# Chat server (stationapi).
if [[ "$backend" == ORACLE && ! -s chat/var/stationapi/stationchat.db ]]; then
    mkdir -p chat/var/stationapi
    sqlite3 chat/var/stationapi/stationchat.db < chat/init_database.sql
fi
if [[ $mode == prebuilt ]]; then
    # Each game process tries to create the same shared chat rooms at launch.
    # Keep other Station Chat diagnostics, including database errors, visible.
    (cd chat && exec ./stationchat) > >(
        grep --line-buffered -vF 'ChatAPI Result Exception: [ROOM_ALREADYEXISTS] ChatRoom already exists'
    ) &
else
    (cd chat && ./stationchat > /var/log/stationchat.log 2>&1 &)
fi

ant create_symlinks
cd exe/linux
rm -f .shutdown
if [[ $mode == prebuilt ]]; then
    rm -f /tmp/swg-ready
    # Follow the same readiness signal as ant start, including loss of readiness.
    ./bin/LoginServer -- @servercommon.cfg > >(
        while IFS= read -r line; do
            printf '%s\n' "$line"
            case "$line" in
                *"Cluster $SWG_CLUSTER is ready for players."*) touch /tmp/swg-ready ;;
                *"Cluster $SWG_CLUSTER is not ready for players."*) rm -f /tmp/swg-ready ;;
            esac
        done
    ) 2>&1 &
else
    ./bin/LoginServer -- @servercommon.cfg &
fi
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
    if [[ $mode == prebuilt ]]; then rm -f /tmp/swg-ready; fi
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
