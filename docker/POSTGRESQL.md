# PostgreSQL in Docker

To name a single galaxy at character selection, set `SWG_CLUSTER_DISPLAY_NAME=Rothana` in `docker/.env.postgresql` and recreate the game container after a clean shutdown. Keep `SWG_CLUSTER` equal to the stored cluster name. LoginServer advertises the label only for that cluster. Use a unique name of 1–24 ASCII letters, digits, underscores or hyphens. Empty or invalid labels fall back to the stored name. The label leaves the numeric cluster ID, account galaxy identifier and saved characters unchanged. Clients may use a fresh profile directory for a new name.

The bundled image omits upstream veteran debug settings that grant all rewards or enable a debug age override. Configure veteran time explicitly if you need a fixed age for testing. The database health check runs a query over the game network with the game credentials. A volume with a failed first initialization needs diagnosis before use. Preserve existing volumes and check the PostgreSQL logs before attempting recovery.

The [optional account deployment](ACCOUNTS.md) adds Keycloak, account and audit services and the Angular console. Standalone remains the default.

The [PostgreSQL Compose file](docker-compose.postgresql.yml) runs PostgreSQL 19 and a 64-bit game server. Use `docker/postgresql.sh` for the `swg-postgresql` project. The database volume mounts at `/var/lib/postgresql`, and Station Chat has its own volume. The [Oracle project](README.md) uses separate settings and storage.

Commands below run from the **root of swg-main**. Install Git, Docker with Compose v2 and OpenSSL. Keep the development defaults on a private test network. The supplied game configs enable development mode and administrator access. Allow memory for the game as well as the database and build tools. The [VM sizing notes](../docs/postgresql/INSTALL.md#fresh-installation) describe the full planet list.

**Existing world?** Keep the original project name, volumes and passwords. If you used the earlier versioned wrapper, copy its private settings into `docker/.env.postgresql` and set `COMPOSE_PROJECT_NAME` there to the name shown by `docker compose ls --all`. Check `docker/postgresql.sh ps -a` before following the [update instructions](#back-up-restore-and-update).

## New player tutorial

Fresh builds enable the tutorial. If you trim the planet list, keep both `newbieTutorialEnabled=1` and `startPlanet=tutorial` in the rendered `exe/linux/localOptions.cfg` or disable both together. The choice applies at character creation. Restarting with the tutorial enabled leaves existing characters where they are.

The PostgreSQL image fetches a clean copy of the configs repository. When changing the defaults, update both the `exe` submodule and `CONFIGS_REVISION` in `docker/Dockerfile.postgresql` to the same published commit.

## Fresh installation

Use `install` only for an empty destination. Check `docker compose ls --all` first. If `swg-postgresql` is taken, choose an unused project name in the [private settings](#private-settings) before installing. Omit `-b feature/opt-in-accounts-compose` after the release lands on master.

```sh
git clone -b feature/opt-in-accounts-compose https://github.com/SWG-Source/swg-main.git
cd swg-main
docker/postgresql.sh install
docker/postgresql.sh logs -f swg
```

Wait for `Cluster swg is ready for players.` The default client address is `127.0.0.1` on port `44453`. The game also uses TCP and UDP ports 44451–44453 and 44462–44464. PostgreSQL has no published port.

The wrapper initializes missing repositories, builds the checked-out code, starts PostgreSQL and creates the schema, cluster, templates and chat database before starting the game. Normal starts and updates refuse a missing world or missing chat. To shut down, check the save and restart, use `docker/postgresql.sh stop swg`, `docker/postgresql.sh logs --tail=20 swg` and `docker/postgresql.sh up -d`. Always retain the named volumes.

## Private settings

On first use, `install` and `prepare` create `docker/.env.postgresql` with two independent random passwords if the file is missing. The wrapper ignores shell overrides for the project name and both passwords. Back up the private file. Editing it later does not rotate database passwords.

For a custom installation, first copy [the example](.env.postgresql.example) to `docker/.env.postgresql` with permissions `0600` and set both passwords to different random values.

- `COMPOSE_PROJECT_NAME` selects the project and its pair of named volumes. It defaults to `swg-postgresql`.
- `SWG_PUBLIC_IP` is the local IPv4 address clients will reach. Keep the ports separate from an existing server.
- `SWG_CLUSTER` sets the cluster name. Match the original name for an imported world.
- `MAKE_JOBS` sets the parallel build count.

## Tumbleweed builds

The **game and importer** share the [VM installer](../installer/tumbleweed-packages.sh) for their build dependencies. The database uses the official `postgres:19-bookworm` image.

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
docker/postgresql.sh stop swg
docker/postgresql.sh logs --tail=20 swg
docker/postgresql.sh exec -T postgres pg_dump -U swg -d swg -Fc > "$backup/swg.dump"
docker/postgresql.sh cp swg:/swg-main/chat/var/stationapi "$backup/stationapi"
sqlite3 "$backup/stationapi/stationchat.db" ".backup '$backup/chat.db'"
cp docker/.env.postgresql "$backup/"
git rev-parse HEAD > "$backup/commits"
git submodule status >> "$backup/commits"
```

Keep the entire chat directory including any SQLite journal files. The SQLite backup command needs the SQLite CLI on the host. Test the database backup in a **new** scratch database.

```sh
docker/postgresql.sh exec -T postgres createdb -U postgres -O swg restore_check
docker/postgresql.sh exec -T postgres pg_restore --single-transaction --exit-on-error \
    --no-owner -U swg -d restore_check < "$backup/swg.dump"
docker/postgresql.sh exec -T postgres psql -X -U swg -d restore_check \
    -c 'select count(*) from players' -c 'select * from station_id_scheme'
```

For a release update, review any local changes, including changes inside submodules. In a clean Docker-only checkout, use the following after backing up.

```sh
git pull --ff-only --no-recurse-submodules
git submodule update --init --recursive -- src dsrc stationapi serverdata
docker/postgresql.sh update
docker/postgresql.sh logs -f swg
```

The wrapper builds the selected files, stops the previous game if it was running, checks the database and account rule, applies additive template changes and starts the game. It will not replace conflicting template IDs. Check the player roster, balances, inventory and mail before reopening. Preserve the prior images and backup together for rollback.

The first update from an earlier PostgreSQL build converts [packed game strings](../src/game/server/database/postgresql/README.md#packed-strings-and-existing-postgresql-worlds) once while the game is stopped. Use `update` before starting a new image on an older volume. Keep the `public.swg_text_format` view in backups and restore the previous database together with its matching game image if you need to roll back.

## Optional Oracle migration

Use a separate checkout and an unused destination. **Skip `install`.** Review [source preparation, limitations and rollback](../docs/postgresql/INSTALL.md#optional-oracle-migration). The importer expects a version 272 combined schema with the original station ID rule recorded. Custom tables, separate login databases, external applications and nonstandard PL/SQL need separate review. Check the [packed-field counts and auction examples](../src/game/server/database/postgresql/docs/driver-review.md#repeat-before-release) during rehearsal.

1. Run `docker/postgresql.sh prepare` to build the game and start only PostgreSQL. Edit `docker/.env.postgresql` to match the original `SWG_CLUSTER` and intended game address. Keep the generated passwords unchanged.
2. Rehearse against a restored source copy. Supply the Oracle address as reachable **from the container**. The import job uses a read-only Oracle transaction and verifies the cluster, account evidence, table contents, integer ranges and sequence watermarks. The default invocation rolls back.

```bash
docker/postgresql.sh --profile migration build migrate
export SWG_ORACLE_DSN=oracle-copy.example:1521/FREEPDB1
export SWG_ORACLE_USER=swg
read -rsp 'Source Oracle password ' SWG_ORACLE_PASSWORD
echo
export SWG_ORACLE_PASSWORD
docker/postgresql.sh --profile migration run --rm migrate
```

3. Review the counts and any extra tables reported. For final cutover, stop all source writers, confirm the world save, and back up the source database and [Station Chat](README.md#preserve-oracle-chat-before-replacing-a-container). Leave Oracle accessible. Set the source variables for the final schema, repeat the rehearsal and review it. Commit only after those checks pass.

```sh
docker/postgresql.sh --profile migration run --rm migrate --commit
unset SWG_ORACLE_DSN SWG_ORACLE_USER SWG_ORACLE_PASSWORD
docker/postgresql.sh restore-chat /secure/path/chat.db
docker/postgresql.sh update
```

`restore-chat` validates a self-contained SQLite backup and refuses to overwrite existing chat. For a source that never used Station Chat, the clean `stationapi/extras/stationchat.db.dist` can be supplied explicitly. The update activates the transferred world and installs the SQL views used by the [character snapshot](../src/game/server/database/postgresql/tests/capture_character_state.sql). If chat restoration or activation fails after the commit, keep the game stopped, fix that step and resume there. Do not repeat the import into the populated database.

Keep the destination isolated. After activation and before the first login, capture a known character's state. Run this from the checkout, replacing the example ID with the original character object ID. Save the output outside the checkout. Use the same query to compare the character after logout and a saved restart.

```sh
docker/postgresql.sh exec -T postgres psql -XwqAt -U swg -d swg -v character_id=12345678 \
    < src/game/server/database/postgresql/tests/capture_character_state.sql
```

Test known accounts and mail across logout and restart. Keep the old server stopped and intact until acceptance. Before new player writes, you can stop the destination and resume the original. Progress after cutover does not replicate back.

## Integration tests

The [database guide](../src/game/server/database/postgresql/README.md) covers SQL, driver and migration tests. To run them against a fresh disposable database using the game image, use an unused name and leave the game database alone.

```sh
docker/postgresql.sh exec -T postgres createdb -U postgres -O swg swg_pg_test
docker/postgresql.sh run --rm --no-deps -T --entrypoint bash \
    -e SWG_PG_TEST_DATABASE=swg_pg_test -e SWG_PG_TEST_BUILD=/swg-main/build \
    swg src/game/server/database/postgresql/tests/run.sh
```
