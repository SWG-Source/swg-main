# Run the 64-bit server with PostgreSQL

Use this Compose file to build the current checkout with libpq and PostgreSQL 16. The default `docker-compose.yml` and the default CMake build still use Oracle. Choose the backend at build time. The PostgreSQL image needs no Oracle client. Station chat keeps its own SQLite database.

## Review the two branches

Review the [build and Docker changes in swg-main](https://github.com/SWG-Source/swg-main/compare/master...postgresql) and the [driver, schema, importer and tests in src](https://github.com/SWG-Source/src/compare/master...postgresql). Both branches are named `postgresql`. The parent keeps all five submodule pins unchanged, so a recursive clone initially checks out the original server source.

Start in a separate directory. Switch `src` to its own review branch after cloning.

```sh
git clone --branch postgresql --recurse-submodules https://github.com/SWG-Source/swg-main.git swg-postgresql-review
cd swg-postgresql-review
git -C src switch --track origin/postgresql
test -f src/game/server/database/postgresql/manage.sh
```

Git will show `src` as modified in the parent. Leave it unstaged. A later `git submodule update` can restore the old pin. To return to the review branch, run `git -C src switch postgresql`, then `git -C src pull --ff-only`.

## Prepare a test build

The image builds the submodules in your working tree. The native server on this branch expects Java methods missing from the pinned `dsrc`. Before building, select the matching scripts, configuration and server data used for testing. These commands only change the local checkout. Leave the resulting submodule changes unstaged. The existing `stationapi` pin already matches.

```sh
git -C dsrc switch --detach 2e2f2abed98e
git -C exe switch --detach 920845a9fc6c
git -C serverdata switch --detach 169a27866101

cp docker/.env.postgresql.example docker/.env.postgresql
chmod 600 docker/.env.postgresql
```

Edit `docker/.env.postgresql` first.

- Set two distinct random passwords for `SWG_PG_ADMIN_PASSWORD` and `SWG_PG_PASSWORD`. They initialize the new database volume once. Later edits to the file alone will not rotate database credentials.
- Set `SWG_PUBLIC_IP` to the local address your game clients can reach. The default is loopback. The server binds TCP and UDP ports 44451–44453 and 44462–44464 there. Use an unused address or a different host if another cluster occupies those ports. The stock game config enables development mode and gives players administrative privileges. Keep it on a private test network.
- Set `SWG_CLUSTER` to the saved cluster name for a migration. The default is `swg`. The official setup uses one combined login and game database.
- Adjust `MAKE_JOBS` to control native build parallelism. Plan for the time and disk space needed to compile a complete server and its data. The checked-in planet list controls the number of game processes.

Use this shell function in the commands below. The project name and volumes are separate from the Oracle stack. The database has no published host port.

```sh
swg_postgres() {
    docker compose -p swg-postgresql --env-file docker/.env.postgresql \
        -f docker/docker-compose.postgresql.yml "$@"
}
swg_postgres config --quiet
swg_postgres build swg
```

## Optional database tests

After building the server, you can run the SQL and native integration tests without starting the game or publishing ports. These commands create a separate test database. Use a fresh name for each run. The suite writes fixtures and reserves object IDs, so keep it away from your world database.

```sh
swg_postgres up -d --wait postgres
swg_postgres exec -T postgres createdb -U postgres -O swg swg_pg_test
swg_postgres run --rm --no-deps -T --entrypoint bash \
    -e SWG_PG_TEST_DATABASE=swg_pg_test -e SWG_PG_TEST_BUILD=/swg-main/build \
    swg src/game/server/database/postgresql/tests/run.sh
```

Look for `PostgreSQL integration tests passed`. The three native tests run inside the game image. The separate `swg` database remains available for a fresh world or import.

## Start an empty world

**For a migration, skip this section.** The first game startup populates the database, which would prevent an import.

```sh
swg_postgres up -d
swg_postgres logs -f swg
```

Wait for the cluster to report that it is ready for players. Fresh setup installs schema 272, seeds the cluster, sets the new account scheme to `gcc32` and loads the compiled templates. Later starts check the schema, update the address and install the server routines without resetting any IDs, limits or existing template rows.

## Import a world from Oracle

Use this **offline** path for a single combined Oracle schema at version 272. The source needs the recorded station ID scheme (`gcc32` or `gcc64`). See the [station ID guide](../src/game/server/database/tools/station_id_scheme/README.md) for an unlabelled database. Upgrade and resolve that on a copy first. The importer never runs the Oracle update scripts.

1. Back up Oracle and your chat data. Rehearse on a restored copy. For a final transfer, shut the source game cluster down normally, wait for the final save and keep the game stopped. Leave the Oracle database accessible to the import container. A read-only transaction gives the importer a consistent view, but later writes to the source will not be replicated.
2. Start **only** the new PostgreSQL service and build the optional importer. The target database must be empty.

   ```sh
   swg_postgres up -d --wait postgres
   swg_postgres build migrate
   ```

3. Provide a network-reachable Oracle service and the schema owner's credentials in the current shell. For example, in Bash use the following, substituting the source host and user. The import container has its own loopback address.

   ```bash
   export SWG_ORACLE_DSN='oracle-copy.example:1521/FREEPDB1'
   export SWG_ORACLE_USER='swg'
   read -rsp 'Source Oracle password ' SWG_ORACLE_PASSWORD
   echo
   export SWG_ORACLE_PASSWORD
   swg_postgres run --rm migrate
   ```

4. The default run performs the copy and validation, reports counts and rolls back. Check any additional tables reported. Only the standard 79 persistent tables and five sequences are covered. The importer excludes session-local scratch tables and custom schema extensions. A column mismatch, invalid ID range, unsupported version or populated destination aborts the import. On success, repeat with `--commit` to persist the data.

   ```sh
   swg_postgres run --rm migrate --commit
   unset SWG_ORACLE_DSN SWG_ORACLE_USER SWG_ORACLE_PASSWORD
   swg_postgres up -d swg
   swg_postgres logs -f swg
   ```

5. Verify the original account sees the expected characters. Enter the world, check inventory and balances, sign out, stop and restart the cluster, and verify the same state again. Keep the original backup and Oracle data until acceptance. Custom Oracle SQL and external administration tools require separate ports. The chat SQLite file is outside this conversion.

Before players start making changes, rollback consists of stopping the new project and restarting the saved Oracle cluster. After players make changes on PostgreSQL, switching back to the old data would lose those changes. There is no reverse sync.

## Verify, stop and back up

```sh
swg_postgres exec -T postgres psql -X -U swg -d swg -v ON_ERROR_STOP=1 <<'SQL'
select * from version_number;
select * from station_id_scheme;
select name, num_characters from cluster_list;
select count(*) as templates from object_templates;
select count(*) as characters from players;
select count(*) as objects from objects;
select start_id from free_object_ids where end_id is null;
SQL
swg_postgres stop swg
swg_postgres logs --tail=15 swg
swg_postgres exec -T postgres pg_dump -U swg -d swg -Fc > swg-postgresql.dump
swg_postgres stop postgres
```

Wait for the saved-and-stopped message before taking the backup. Back up the separate chat volume as well if its data matters. Use `swg_postgres up -d` to restart. Keep the named volumes. Removing them deletes the world and chat data.

You can rehearse a restore in a separate empty database while the game stays stopped. The following example leaves the original `swg` database in place.

```sh
swg_postgres up -d --wait postgres
swg_postgres exec -T postgres createdb -U postgres -O swg restore_check
swg_postgres exec -T postgres pg_restore --exit-on-error -U swg -d restore_check < swg-postgresql.dump
swg_postgres exec -T postgres psql -X -U swg -d restore_check -c 'select count(*) from players'
```

After a source update, rebuild the game image before starting it. To replace the template list deliberately while the game is stopped and PostgreSQL is running, use `swg_postgres run --rm --entrypoint bash swg src/game/server/database/postgresql/manage.sh templates build/templates.sql`.

See [native builds and integration tests](../src/game/server/database/postgresql/README.md) for the driver, database tools, test commands and limitations.
