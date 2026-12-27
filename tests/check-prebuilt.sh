#!/bin/bash
# Exercise the downloaded Compose file, without a checkout, on a disposable world.
set -euo pipefail
: "${SWG_IMAGE:?Set SWG_IMAGE to the local release candidate tag}"
file=$(dirname "$0")/../compose.yaml
tmp=$(mktemp -d)
cp "$file" "$tmp/compose.yaml"
cd "$tmp"
project=swg-test-$(tr -d - </proc/sys/kernel/random/uuid)
export SWG_PUBLIC_IP=127.0.0.1 SWG_CLUSTER=swg SWG_PLANETS=corellia,tatooine
compose() { docker compose -f compose.yaml -p "$project" "$@"; }
cleanup() {
    status=$?
    if (( status )); then
        compose ps -a || true
        compose logs --no-color --tail=100 || true
    fi
    compose down --volumes || true
    rm -f compose.yaml
    rmdir "$tmp"
}
trap cleanup EXIT
postgres() { compose exec -T postgres psql -XwAt -v ON_ERROR_STOP=1 -U swg -d swg -c "$1"; }
start() {
    compose up -d --pull never --wait --wait-timeout 1200
    compose logs --no-color swg | grep -F 'Cluster swg is ready for players.'
    if compose logs --no-color swg | grep -F 'ChatAPI Result Exception: [ROOM_ALREADYEXISTS]'; then
        echo "Routine chat room creation flooded the server log." >&2
        exit 1
    fi
    compose exec -T swg bash -ec '
        test "$(id -u)" != 0
        test ! -e /docker-entrypoint-initdb.d/.admin
        test ! -s chat/var/log/swgchat.log
        test ! -d dsrc
        if command -v g++ || command -v cmake; then exit 1; fi
        test -s build/bin/SwgGameServer
        test "$(grep -c "^startPlanet=" exe/linux/localOptions.cfg)" = 2
        test "$(cat chat/var/stationapi/.release)" = "$(cat /etc/swg/revision)"
        psql -XwAt -v ON_ERROR_STOP=1 -c "select current_user,rolsuper,rolcreatedb,rolcreaterole from pg_roles where rolname=current_user" | grep -xF "swg|f|f|f"
    '
    test "$(postgres "select version_number from version_number")" = 272
    expected=$(compose exec -T swg tail -n 1 build/templates.sql | awk '{print $3}')
    test "$expected" -gt 0
    test "$(postgres "select count(*) from object_templates")" = "$expected"
}
save() {
    compose stop swg
    compose logs --no-color swg | grep -F 'Cluster saved and stopped'
    test "$(docker inspect -f '{{.State.ExitCode}}' "$(compose ps -aq swg)")" = 0
    test "$(postgres 'select last_save_timestamp is not null from clock')" = t
}

start
save
postgres "create table compose_probe as select object_id from objects"
test "$(postgres 'select count(*) from compose_probe')" -gt 0
chat=chat/var/stationapi/stationchat.db
compose run --rm --no-deps -T swg sqlite3 "$chat" 'create table compose_probe as select 29 as id'
compose down
start
compose logs --no-color swg | grep -F 'Starting the saved SWG world.'
verify_saved_world() {
    test "$(postgres 'select count(*) from compose_probe left join objects using (object_id) where objects.object_id is null')" = 0
    test "$(compose exec -T swg sqlite3 -readonly "$chat" 'select id from compose_probe')" = 29
}
verify_saved_world
save

# Simulate a previous image revision. Check the update path as well as a
# plain restart and leave both databases in place throughout the upgrade.
compose run --rm --no-deps -T swg bash -ec 'printf "%040d\n" 0 > chat/var/stationapi/.release'
start
compose logs --no-color swg | grep -F 'Updating the existing SWG world'
verify_saved_world
save
echo "Verified fresh install, player readiness, saved restart, update and persistence of both databases."
