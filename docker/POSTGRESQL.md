# PostgreSQL in Docker

New worlds use PostgreSQL 19 and a 64-bit server. A separate Compose project keeps the new database, chat volume and credentials independent of existing servers.

| Installation | Project | Environment file in `docker/` | Database volume mount |
| --- | --- | --- | --- |
| New PostgreSQL 19 | `swg-postgresql19` | `.env.postgresql19` | `/var/lib/postgresql` |
| Existing PostgreSQL 16 | `swg-postgresql` | `.env.postgresql` | `/var/lib/postgresql/data` |
| Existing Oracle | Your original project | `.env` | [Oracle instructions](README.md) |

Commands below run from the **root of swg-main**. Install Git, Docker with Compose v2 and OpenSSL. Keep the development defaults on a private test network. The supplied game configs enable development mode and administrator access. Allow memory for the game as well as the database and build tools. The [VM sizing notes](../docs/postgresql/INSTALL.md#fresh-installation) describe the 37-zone configuration.

## Fresh PostgreSQL 19 server

For review once the paired branches have been published, use a clean checkout. Omit `-b postgresql` for a future release on master.

```sh
git clone -b postgresql https://github.com/SWG-Source/swg-main.git
cd swg-main
docker/postgresql19.sh install
docker/postgresql19.sh logs -f swg
```

Wait for `Cluster swg is ready for players.` The default client address is `127.0.0.1` on port `44453`. The game also uses TCP and UDP ports 44451–44453 and 44462–44464. PostgreSQL has no published port.

The wrapper initializes missing repositories, builds the checked-out code, starts the database, and explicitly creates the schema, cluster, templates and chat database before starting the game. It generates two independent random passwords in a private `docker/.env.postgresql19` if the file does not exist. The wrapper always reads these passwords from that file, even in a shell with credentials exported for another project. Back up the file. Changing it later does not rotate the database passwords.

To customize the first installation, copy `docker/.env.postgresql.example` to `docker/.env.postgresql19` with permissions `0600` first. Set both passwords to different random values. Set `SWG_PUBLIC_IP` to the local IPv4 address clients will reach, `SWG_CLUSTER` to the intended cluster and `MAKE_JOBS` to the desired parallel build count. Keep the ports separate from an existing server. The image uses clean configuration templates so a native checkout's rendered database passwords are never required by the Docker build.

Use `install` only for a new, empty destination. Normal starts and updates refuse a missing world or missing chat. For an existing installation, use `docker/postgresql19.sh stop swg`, `docker/postgresql19.sh logs --tail=20 swg` and `docker/postgresql19.sh up -d` to shut down, check the save and restart. Always retain the named volumes.

## Tumbleweed builds

The **game and importer** share the [VM installer](../installer/tumbleweed-packages.sh) for their build dependencies. The database services keep their official PostgreSQL 19 and 16 images and separate data volumes. The Oracle Dockerfile is unchanged.

By default `install`, `prepare` and `update` pull the current Tumbleweed base. The build synchronizes that disposable base to the published OSS repository before installing packages, since the registry can publish a newer snapshot first. This may move some base packages back one snapshot. The host and existing database are unaffected.

To match a VM release, read `/etc/swg/tumbleweed-snapshot` from the prepared VM and set `TUMBLEWEED_SNAPSHOT` to that eight-digit date in the project's environment file. Compose passes it to the game and importer. A dated build synchronizes the corresponding base image with the signed [snapshot repository](https://download.opensuse.org/history/). This also brings minimal container libraries such as libcurl in line with the VM. Remove the override to resume rolling builds.

For a clean toolchain check, run this from the repository root. Use `--build-arg TUMBLEWEED_SNAPSHOT=YYYYMMDD` to test a specific available snapshot.

```sh
docker build --pull --no-cache --target toolchain -f docker/Dockerfile.postgresql -t swg-toolchain-check .
docker run --rm swg-toolchain-check cat /etc/swg/tumbleweed-snapshot
docker run --rm swg-toolchain-check cat /etc/swg/build-packages.txt
```

## Back up, restore and update

Use an access-controlled backup directory outside the checkout. Stop all other writers as well. Check the end of the log for `Cluster saved and stopped` before copying data. Use the original project name and files, including any overrides.

```sh
umask 077
backup=$(mktemp -d "$HOME/swg-backup.XXXXXXXX")
docker/postgresql19.sh stop swg
docker/postgresql19.sh logs --tail=20 swg
docker/postgresql19.sh exec -T postgres pg_dump -U swg -d swg -Fc > "$backup/swg.dump"
docker/postgresql19.sh cp swg:/swg-main/chat/var/stationapi "$backup/stationapi"
sqlite3 "$backup/stationapi/stationchat.db" ".backup '$backup/chat.db'"
cp docker/.env.postgresql19 "$backup/"
git rev-parse HEAD > "$backup/commits"
git submodule status >> "$backup/commits"
```

Keep the entire chat directory including any SQLite journal files. The SQLite backup command needs the SQLite CLI on the host. Test the database backup in a **new** scratch database.

```sh
docker/postgresql19.sh exec -T postgres createdb -U postgres -O swg restore_check
docker/postgresql19.sh exec -T postgres pg_restore --single-transaction --exit-on-error \
    --no-owner -U swg -d restore_check < "$backup/swg.dump"
docker/postgresql19.sh exec -T postgres psql -X -U swg -d restore_check \
    -c 'select count(*) from players' -c 'select * from station_id_scheme'
```

For a release update, review any local changes, including changes inside submodules. In a clean Docker-only checkout, use the following after backing up.

```sh
git pull --ff-only --no-recurse-submodules
git submodule update --init --recursive -- src dsrc stationapi serverdata
docker/postgresql19.sh update
docker/postgresql19.sh logs -f swg
```

The wrapper builds the selected files, stops the previous game if it was running, checks the database and account rule, applies additive template changes and starts the game. It will not replace conflicting template IDs. Check the player roster, balances, inventory and mail before reopening. Preserve the prior images and backup together for rollback.

The first update from an earlier PostgreSQL build converts [packed game strings](../src/game/server/database/postgresql/README.md#packed-strings-and-existing-postgresql-worlds) once while the game is stopped. Use `update` before starting a new image on an older volume. Keep the `public.swg_text_format` view in backups and restore the previous database together with its matching game image if you need to roll back. This applies to both the 16 and 19 projects.

## Optional Oracle migration

Use a separate checkout and an unused destination. **Skip `install`.** Review [source preparation, limitations and rollback](../docs/postgresql/INSTALL.md#optional-oracle-migration). The importer expects a version 272 combined schema with the original station ID rule recorded. Custom tables, separate login databases, external applications and nonstandard PL/SQL need separate review. Check the [packed-field counts and auction examples](../src/game/server/database/postgresql/docs/driver-review.md#repeat-before-release) during rehearsal.

1. Run `docker/postgresql19.sh prepare` to build the game and start only PostgreSQL. Edit `docker/.env.postgresql19` to match the original `SWG_CLUSTER` and intended game address. Keep the generated passwords unchanged.
2. Rehearse against a restored source copy. Supply the Oracle address as reachable **from the container**. The import job uses a read-only Oracle transaction and verifies the cluster, account evidence, table contents, integer ranges and sequence watermarks. The default invocation rolls back.

```bash
docker/postgresql19.sh --profile migration build migrate
export SWG_ORACLE_DSN=oracle-copy.example:1521/FREEPDB1
export SWG_ORACLE_USER=swg
read -rsp 'Source Oracle password ' SWG_ORACLE_PASSWORD
echo
export SWG_ORACLE_PASSWORD
docker/postgresql19.sh --profile migration run --rm migrate
```

3. Review the counts and any extra tables reported. For final cutover, stop all source writers, confirm the world save, and back up the source database and [Station Chat](README.md#preserve-oracle-chat-before-replacing-a-container). Leave Oracle accessible. Set the source variables for the final schema, repeat the rehearsal and review it. Commit only after those checks pass.

```sh
docker/postgresql19.sh --profile migration run --rm migrate --commit
unset SWG_ORACLE_DSN SWG_ORACLE_USER SWG_ORACLE_PASSWORD
docker/postgresql19.sh restore-chat /secure/path/chat.db
docker/postgresql19.sh update
```

`restore-chat` validates a self-contained SQLite backup and refuses to overwrite existing chat. For a source that never used Station Chat, the clean `stationapi/extras/stationchat.db.dist` can be supplied explicitly. The update activates the transferred world and installs the SQL views used by the [character snapshot](../src/game/server/database/postgresql/tests/capture_character_state.sql). If chat restoration or activation fails after the commit, keep the game stopped, fix that step and resume there. Do not repeat the import into the populated database.

Keep the destination isolated. After activation and before the first login, capture a known character's state. Run this from the checkout, replacing the example ID with the original character object ID. Save the output outside the checkout. Use the same query to compare the character after logout and a saved restart.

```sh
docker/postgresql19.sh exec -T postgres psql -XwqAt -U swg -d swg -v character_id=12345678 \
    < src/game/server/database/postgresql/tests/capture_character_state.sql
```

Test known accounts and mail across logout and restart. Keep the old server stopped and intact until acceptance. Before new player writes, you can stop the destination and resume the original. Progress after cutover does not replicate back.

## Existing PostgreSQL 16 servers

Keep using the original files, project name and volumes. Define this function in the shell, adjusting the project name if you originally customized it.

```sh
swg_postgres16() {
    docker compose -p swg-postgresql --env-file docker/.env.postgresql \
        -f docker/docker-compose.postgresql.yml "$@"
}
swg_postgres16 ps
```

After a saved shutdown and backup as above, the 16 project can use the new game build with the existing database. Use `swg_postgres16 build swg`, `swg_postgres16 up -d --wait postgres`, `swg_postgres16 run --rm --no-deps -T swg bash /entrypoint.sh update` and `swg_postgres16 up -d swg`. A normal restart can use `swg_postgres16 up -d`. Startup requires the saved chat volume. Restore it from backup if necessary.

## Optional PostgreSQL 16 to 19 upgrade

A PostgreSQL major upgrade is a separate operation. Keep the original 16 volume and environment intact. Never point a 19 container at the old data directory. The [official image changed its volume layout](https://github.com/docker-library/docs/blob/master/postgres/README.md#pgdata). The following example uses a [logical backup and restore](https://www.postgresql.org/docs/19/upgrading.html) with the standard owner and database.

1. Use `swg_postgres16 stop swg`. Confirm the final save, stop other writers and use the backup commands above with `swg_postgres16` and `.env.postgresql` in place of the 19 equivalents. Keep the 16 database running for `pg_dump`. Test the backup and retain the old installation.
2. Run `docker/postgresql19.sh prepare`. Match the original cluster name and intended game address in `docker/.env.postgresql19`. Confirm the destination is separate and empty.
3. Restore the data and chat, keeping the 16 game stopped.

```sh
docker/postgresql19.sh exec -T postgres pg_restore -U swg --no-owner \
    --single-transaction --exit-on-error -d swg < "$backup/swg.dump"
docker/postgresql19.sh restore-chat "$backup/chat.db"
docker/postgresql19.sh update
```

4. Verify both the data and gameplay before allowing writes. Keep the 16 backup and volumes through acceptance. To roll back before reopening, stop the 19 game and resume the original 16 project.

## Integration tests

The [database guide](../src/game/server/database/postgresql/README.md) covers SQL, driver and migration tests. To run them against a fresh disposable database using the 19 game image, use an unused name and leave the game database alone.

```sh
docker/postgresql19.sh exec -T postgres createdb -U postgres -O swg swg_pg_test
docker/postgresql19.sh run --rm --no-deps -T --entrypoint bash \
    -e SWG_PG_TEST_DATABASE=swg_pg_test -e SWG_PG_TEST_BUILD=/swg-main/build \
    swg src/game/server/database/postgresql/tests/run.sh
```
