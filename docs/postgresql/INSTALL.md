# Install, update or migrate a server

| Goal | Where to run it | Command |
| --- | --- | --- |
| New PostgreSQL 19 world | Prepared VM, as `swg` in `~` or `~/swg-main` | `ant swg` |
| First install from the VM menu | Clean VM user account | **Install SWG Server** or `swg-install` |
| Open a world | Installed checkout | `ant start` |
| Save and shut down | Same checkout | `ant stop` |
| Update a stopped world on its current database | Same checkout | `ant update_swg` |
| Copy an Oracle world | Separate, unused PostgreSQL checkout | [Begin with `ant prepare_migration`](#optional-oracle-migration) |
| New Docker project | Top of a separate checkout | [`docker/postgresql19.sh install`](../../docker/POSTGRESQL.md) |

See the [release checks and verification record](INSTALL_READINESS.md) for tested versions and remaining release gates. The VM image recipe lives in this branch. The older Oracle appliance still uses Oracle. Downloading that appliance and pulling a new checkout will not provision a PostgreSQL service.

## Fresh installation

Choose the size of the world before the first `ant start`.

- **Full world (37 zones)**. Plan for 20 GiB or more of guest RAM and leave the host enough memory of its own. The [original VM guide](https://github.com/SWG-Source/swg-main/wiki/Initial-Setup-Of-The-Virtual-Machine-VM-version-3.0-%28%22Irish%22%29) recommended 16 GiB. A test guest with 16 GiB and 4 GiB of compressed swap completed the full startup and save, with as little as 155 MiB available. A desktop, additional players and a populated world will need more headroom.
- **Small test world**. With 8 GiB, install normally, then follow the two-zone instructions below **before** running `ant start`.

On a prepared VM, log in as `swg`. Run these commands from your home directory. The [home launcher](../../installer/vm-build.xml) clones the checkout on first use and passes commands to its Ant build. The same commands work in `~/swg-main`. You can also choose **Install SWG Server** or run `swg-install` to install.

```sh
ant swg
ant start
```

The installer initializes missing submodules, selects the matching source, builds the server and Station Chat, compiles Java and game data, and validates the output. PostgreSQL then installs the schema, seeds the world, and loads the templates together in one transaction. Use the same `ant swg` to retry a failed first installation after correcting its cause.

`ant start` returns once LoginServer reports that the cluster is ready. Use `tail -f .swg/login.log .swg/world.log` in another terminal inside `~/swg-main` to follow startup. Chat has its own `.swg/chat.log`. Ant waits up to 30 minutes by default. To change this, set `start_timeout` in seconds in `local.properties`. Set it to `0` to return once the processes have launched. A timeout leaves the processes available for diagnosis. Check the logs before retrying.

A single `Parent process exited!` in `.swg/login.log` immediately after readiness can refer to the Ant launcher returning. [LoginServer](../../src/engine/server/application/LoginServer/src/shared/LoginServer.cpp) keeps running in that case. Confirm a login and investigate any loss of connectivity or warnings from other services.

For an attached console, use `./startServer.sh` or `./exec.sh` from the checkout. These launchers stay in the foreground and display live output. `./startWithLogging.sh` also writes `output.log`. Ctrl+C or a termination signal to the launcher requests a saved shutdown. If a service manager previously expected `ant start` to stay in the foreground, have it run `startServer.sh` and use `ant stop` as the stop command. Allow enough time for the world save.

The stock game configuration is for development. Review login, administrator privileges, network bindings and enabled planets before opening it to players. For a smaller test world, run `ant swg` first. Then edit `~/swg-main/exe/linux/localOptions.cfg`. Put `#` before each `startPlanet=` line except `startPlanet=corellia` and `startPlanet=tatooine` and save before running `ant start`. This combination worked with 8 GiB of RAM. Launching all 37 zones on the same 8 GiB test guest made it unresponsive.

### Building the VM image

This one-time work is for the image maintainer. Start with a clean x86-64 [openSUSE Tumbleweed VM](https://download.opensuse.org/tumbleweed/appliances/) from a recent published snapshot. Use a normal writable installation with systemd. Use a separate build checkout or the `installer` directory copied from the intended release. Run as root.

```sh
SWG_INSTALL_BRANCH=postgresql bash installer/prepare-vm.sh
```

Use `master` for a release after both repositories have landed. The script installs the [shared build tools](../../installer/tumbleweed-packages.sh) and PostgreSQL 19 from the snapshot's standard OSS repository, initializes `/var/lib/pgsql/swg19`, enables `swg-postgresql.service`, and creates a dedicated database owned by the unprivileged `swg` role. Authentication uses the local socket under `/run/postgresql` and the Linux account of the same name. The database listens only on the local socket. No shared game database password is needed.

Provisioning reads the snapshot date from `/etc/os-release` and uses the matching [openSUSE archive](https://download.opensuse.org/history/) for the entire transaction. It leaves the normal system repositories in place. If the date has expired, start from a current image or [update the clean system](https://doc.opensuse.org/documentation/tumbleweed/updating_upgrading_reverting/) with `zypper dup`, reboot and retry. Never mix Leap repositories with Tumbleweed.

The compiler, JDK, Python 3, SQLite, PCRE2 and other libraries follow the distribution defaults. PostgreSQL stays on major 19. Record `/etc/swg/tumbleweed-snapshot` and `/etc/swg/build-packages.txt` with the release and use the same date for the [Docker build](../../docker/POSTGRESQL.md#tumbleweed-builds). The archive has limited retention, so keep the tested VM and Docker images.

Install operating system updates separately from game updates. Back up the world and chat, stop the server, test the distribution upgrade on a copy and rebuild with `ant swg` before starting the updated server. Neither Ant nor the shortcut upgrades the OS or changes PostgreSQL major versions.

The minimal test VM used 8.1 GiB of an 18 GiB root filesystem after a clean build. Leave additional room for a desktop, a second copy of binaries and data during updates, database growth and logs. Store backups outside the VM. Arrange a normal first login for `swg` in the appliance, including the desktop environment if the menu shortcut is wanted. Keep credentials and private Git configuration out of the image. Ship with an empty database and without a previously rendered checkout. After reboot, verify `systemctl is-active swg-postgresql` and, from a new `swg` login, `psql -XwAtc 'select current_user, current_database(), version()'`. The service should start automatically. Use a separate copy to run the full acceptance checks before distributing the image.

### Using a prepared host outside the VM

Use a dedicated, empty UTF-8 PostgreSQL 19 database. Its owner needs `CREATE` on `public` and temporary table access. Keep `public` first in the search path. Install the build tools, matching libpq headers and client, a 64-bit JDK and the other dependencies listed in [tumbleweed-packages.sh](../../installer/tumbleweed-packages.sh). For review, use the paired branches after they are published.

```sh
git clone -b postgresql https://github.com/SWG-Source/swg-main.git
cd swg-main
```

The `postgresql` parent selects `src/postgresql`. The release parent selects `src/master`. No manual submodule switches are needed. Use `local.properties` for site overrides. For example, a TCP connection to a preconfigured database on an openSUSE host can use the following settings.

```properties
db_backend = POSTGRESQL
bits = 64
# Use the JDK running Ant. A site can also set an absolute JDK path.
java_home.64 = ${java.home}
dbip = 127.0.0.1
pg_port = 5432
pg_major = 19
db_service = swg
db_username = swg
db_password = @libpq
cluster_name = swg
```

Use a [libpq password file](https://www.postgresql.org/docs/19/libpq-pgpass.html) readable only by the game account for password authentication. Use a blank `dbip` for a local socket and keep `PGHOST` set to the same socket directory. The VM sets this automatically. Unset `PGHOSTADDR` and `PGSERVICE` so that a shell setting cannot redirect the connection. Set the internal game address with `ADDR4` if automatic detection chooses the wrong interface. `bind_interface` can select a device explicitly. Then run `ant swg`. The [database guide](../../src/game/server/database/postgresql/README.md) covers lower-level commands.

## Updating an existing installation

Keep your existing checkout, database, local settings and chat together. There is no requirement to convert Oracle or upgrade PostgreSQL 16 to 19. For Docker see the separate [Oracle chat backup](../../docker/README.md#preserve-oracle-chat-before-replacing-a-container) and [PostgreSQL volume](../../docker/POSTGRESQL.md) instructions.

1. Schedule downtime. On the old release, use the normal in-game saved shutdown or its documented graceful shutdown. Some older `ant stop` targets forcibly kill processes. After the new launcher is installed, `ant stop` requests a final save and waits for the game servers to exit.
2. Back up the database, `chat/`, `exe/linux/`, `local.properties`, any web settings, and `.swg/` if present. Record the parent and submodule commits and keep the previous build available. Rehearse the update on a restored copy.
3. For the first update from the old Ant scripts, review `git status` in each repository. If site settings are in tracked `build.properties`, save the overrides in `local.properties` and reconcile the tracked file before pulling. On the intended tracking branch, run `git pull --ff-only --no-recurse-submodules` in the parent **before** invoking Ant. Ant can otherwise continue using the original update steps after fetching the replacement scripts. Those steps start submodule pulls in the background. Wait until the paired release exists on the branch you follow.
4. Run `ant update_swg`. The updater fast-forwards the parent, rereads its build scripts, checks the selected submodule revisions, and waits for Git to finish before building. Review `.swg/revisions`. The updater carries forward unstaged settings in the four rendered game configs when Git can combine the edits cleanly. It keeps the credentials out of the Git index. A failed fetch, divergent history, staged config change on an incoming path or conflicting edit stops the operation. Reconcile the reported files before retrying. There is no automatic reset.
5. Run `ant start` and check a known player's roster, inventory, balances and mail before reopening. Reconnect after a normal logout and restart.

### First update from an earlier PostgreSQL build

Follow the stopped update above. This release upgrades the [storage of embedded NULs](../../src/game/server/database/postgresql/README.md#packed-strings-and-existing-postgresql-worlds) in the same database. The first update scans game text and can take longer on a large world. Keep the complete database backup including views. The driver checks `public.swg_text_format` at startup, so a plain restart of the new build against the earlier database will stop with an upgrade message.

The old PostgreSQL branch used tabs for NUL separators in auction names. An update preserves that interpretation for existing listings. If you need to distinguish a literal tab from a separator in an old listing, consult the original Oracle values. New writes preserve both characters. Check an active listing with a quantity and a non-ASCII name after restarting. Roll back only by restoring the **matching** database, chat, configuration and executables together.

### If the old updater has already run

Leave the server stopped until Git, the compiled files and the database agree. The old Ant process starts Git jobs in the background. When it reloads the account check in this release, the installer verifies that every submodule contains at least the pinned revision and has no staged changes. Older scripts can skip that check or run Oracle updates before it. Wait for all Git jobs to finish. Record the current revisions and compare them to your pre-update backup and the intended release. Check the index as well as the working directory.

```sh
git status --short --branch
git submodule status
git -C src status --short --branch
git -C src diff --stat
git -C src diff --cached --stat
```

A clean detached submodule is normal after a recursive clone. The new updater can advance it. If the source was unavailable, confirm the correct release now exists on the remote. Unexpected staged changes or an unfinished checkout require review. Preserve local work and avoid a blanket reset. If necessary, restore the matching checkout, game files, chat and database from the stopped backup. Then repeat the parent pull and `ant update_swg` in that order.

### Settings and failure recovery

- Explicit `-D` and `local.properties` values take precedence. The installer remembers the backend, architecture, database endpoint, cluster, tool paths and PostgreSQL major in `.swg/install.properties`. It does not copy a database password into that file. Keep it with the installation. Database or architecture conflicts require review. Use a separate checkout for a conversion.
- With no saved choice, an existing binary or CMake cache supplies its architecture. Old Oracle hosts keep the Oracle defaults, including the 32-bit fallback. The new VM profile and fresh hosts without Oracle select PostgreSQL 19 and a 64-bit server. Standalone source builds retain their own settings.
- Updates require an existing world. They preserve the clock, ID ranges, limits and additional templates. New mappings are added. Conflicting template IDs fail. Use `ant configure_limits` only to apply a deliberate change. A missing chat database must be restored. For a server that has never used chat, install the clean `stationapi/extras/stationchat.db.dist` at `chat/var/stationapi/stationchat.db` only after confirming there is no chat history to recover.
- The old Oracle account checker lacks the `verify` command. If an update encounters it before compilation, Ant can rebuild the checker in the current checkout. An outdated checker at startup, a missing build or a mismatched build directory needs a stopped update. Check the source revision and CMake paths first. Do not change the recorded rule to fix a tool version error.
- For an unlabelled Oracle installation, the updater examines saved account names before changing the schema. If evidence is incomplete, establish the rule from the original server history. Only then set `station_id_scheme = gcc32` or `station_id_scheme = gcc64` in `local.properties`. Mixed evidence needs investigation. See the [account compatibility guide](../../src/game/server/database/tools/station_id_scheme/README.md). A 64-bit server can use either rule. Migration preserves the recorded rule.
- Keep space for the build plus a copy of binaries and compiled data. A failed build restores previous files. If a hard interruption leaves `.swg/previous`, preserve that directory and recover its files at their original relative paths before retrying. Keep `.swg/pending.properties` during a fresh install retry. Git revisions and Oracle DDL are outside the file rollback. After a database failure, check the schema and restore a matched backup if necessary. Never start a mismatched build against a partially updated database.
- For a PostgreSQL major upgrade, use a [supported upgrade method](https://www.postgresql.org/support/versioning/) and a separate installation. A new image tag cannot upgrade an old data directory. See the [16 to 19 example](../../docker/POSTGRESQL.md#optional-postgresql-16-to-19-upgrade).

## Optional PostgreSQL 16 to 19 upgrade on a VM

An existing 16 installation can keep using its own PostgreSQL 16 database. To move to 19, use a separate prepared VM, the original cluster name and a **logical** database backup. Keep the original database, checkout and chat intact. There is also a [Docker procedure](../../docker/POSTGRESQL.md#optional-postgresql-16-to-19-upgrade).

1. Rehearse with a stopped copy of the source. For the final transfer, shut down the game and stop all writers. With the source database still running, use `pg_dump -Fc -d swg -f /secure/path/swg.dump` as the owner and `sqlite3 chat/var/stationapi/stationchat.db ".backup /secure/path/chat.db"`. Adapt the database and connection settings to your installation. Transfer both backups privately to the new VM and keep copies off the machine.
2. On the **new** VM, log in as `swg`. These commands assume the default database and cluster, a combined SWG schema and an unused destination. Check that `psql -XwAtc "select count(*) from information_schema.tables where table_schema='public'"` prints `0`. Run `swg-install checkout` to fetch the installer. Leave the game database empty until the restore. Avoid `ant prepare_migration` here because it reserves the destination for the Oracle importer.

```sh
cd ~/swg-main
pg_restore --single-transaction --no-owner --exit-on-error -d swg /secure/path/swg.dump
sqlite3 -readonly /secure/path/chat.db 'pragma quick_check'
```

3. Check that the restore succeeded, that SQLite returned `ok` and that there is no existing `chat/var/stationapi/stationchat.db`. If either step failed, correct the cause on a separate unused destination. Put any custom `cluster_name` in `local.properties` first. Specify PostgreSQL explicitly for the first build because the restored chat already identifies this as an existing installation.

```sh
test ! -e chat/var/stationapi/stationchat.db && \
    install -D -m 0600 /secure/path/chat.db chat/var/stationapi/stationchat.db && \
    ant -Ddb_backend=POSTGRESQL -Dbits=64 swg
```

4. Restore reviewed site settings without copying a 16 server's connection profile or data directory. Check the account ID rule, roster, [player snapshot](../../src/game/server/database/postgresql/tests/capture_character_state.sql) and chat. Use the same version of the snapshot query on both hosts, including the explicit `C` sort order. Test `ant start`, a login, saved stop and reconnect before allowing players to connect. Roll back before new writes by shutting down the destination and resuming the preserved 16 installation.

## Optional Oracle migration

Use a separate VM or checkout with a separate empty database. Keep the old installation intact. **Do not run `ant swg` on this destination first.** It would create a new world. The importer handles one combined version 272 game and login schema. Custom tables, external applications, custom PL/SQL and split schemas need their own conversion. Review the [importer's checks and limitations](../../src/game/server/database/postgresql/README.md#offline-oracle-import).

### Check the Oracle source

Rehearse on a restored copy. As the SWG schema owner, run these read-only queries in SQL Developer or SQL*Plus. Record the owner and service for the connection, and keep the exact cluster name and account rule for comparison.

```sql
SELECT USER AS owner, SYS_CONTEXT('USERENV', 'SERVICE_NAME') AS service_name FROM dual;
SELECT version_number FROM version_number;
SELECT scheme FROM station_id_scheme WHERE id = 1;
SELECT name FROM cluster_list;
SELECT COUNT(*) AS blocked_rows FROM resource_types
WHERE depleted_timestamp BETWEEN 2147483648 AND 4294967295;
```

The [importer](../../src/game/server/database/postgresql/import_oracle.py) expects version **272**, a recorded **gcc32** or **gcc64** scheme and **zero** blocked rows. Upgrade older schemas on the restored copy. If the label is missing, follow the [account rule instructions](../../src/game/server/database/tools/station_id_scheme/README.md). Investigate blocked rows on the copy and run the full [Oracle integer audit](../../src/game/server/database/tools/int32_audit/README.md) before importing.

### Rehearse and transfer

1. Confirm the Oracle service accepts the Python driver's thin mode. Use the original `cluster_name` on the destination. For a custom name on the prepared VM, run `swg-install checkout` and set `cluster_name` in `~/swg-main/local.properties` before preparing the migration.
2. On a fresh VM, run `swg-install migrate`, or use `ant prepare_migration` from the destination checkout. This builds the game and reserves the checkout without initializing the empty database.
3. Set the source connection details in the destination shell. If the Oracle listener is available only on the old VM, you can use SSH from a second terminal on the new VM. For example, run `ssh -NT -o ExitOnForwardFailure=yes -L 127.0.0.1:11521:127.0.0.1:1521 user@old-vm` and keep that session open during the copy. Use `127.0.0.1:11521/your-service` as the DSN and substitute the original service name. With direct access, use the Oracle host and listener port as shown below.

The destination uses the same PostgreSQL settings as a new install. The first transfer creates a private Python environment with the optional drivers. To use an existing environment, set `SWG_IMPORT_PYTHON` to its Python executable.

```sh
export SWG_ORACLE_DSN=oracle-host:1521/FREEPDB1
export SWG_ORACLE_USER=swg
read -rsp "Oracle password " SWG_ORACLE_PASSWORD
echo
export SWG_ORACLE_PASSWORD
ant migrate_check
```

The source connection is read-only. The rehearsal compares counts, values, integer ranges, sequences and account evidence and rolls back the destination. Review warnings, especially skipped tables. Check the packed-field counts for NULs, non-UTF-8 bytes and literal markers against the [driver review and sample SQL](../../src/game/server/database/postgresql/docs/driver-review.md#repeat-before-release). A separator in a vendor name is expected. Leave it in place. Check the original game and chat displays for non-ASCII text before transfer. The installer records which endpoints and cluster passed. A changed source or destination needs a new rehearsal.

4. For cutover, shut down the original game and all other writers, including Station Chat. Back up Oracle, the original configs and the stopped SQLite database. On a native host with SQLite installed, a self-contained copy can be made with `sqlite3 chat/var/stationapi/stationchat.db ".backup /secure/path/stationchat.db"`. Transfer that backup privately. Rehearse again against the final source and confirm the results before committing.

```sh
export SWG_CHAT_BACKUP=/secure/path/stationchat.db
ant migrate_check
# Review the report before running the next command.
ant migrate_commit
unset SWG_ORACLE_PASSWORD SWG_ORACLE_DSN SWG_ORACLE_USER
```

Only a world that never used Station Chat should use `SWG_NO_CHAT=yes` instead of a backup. The commit runs the verification again, activates the PostgreSQL functions, views and cluster address, and installs the checked chat copy. If activation fails after a successful commit, fix the reported issue and use `ant migrate_activate` on the same copy. Avoid repeating the transfer into a populated database.

5. Keep both games stopped and both databases running. Run these queries on the Oracle source and the activated PostgreSQL destination. The cluster names, account rule and both counts should match. Resolve any differences before allowing logins.

```sql
SELECT name FROM cluster_list ORDER BY name;
SELECT scheme FROM station_id_scheme WHERE id = 1;
SELECT COUNT(*) AS players FROM players;
SELECT COUNT(*) AS objects FROM objects;
```

6. Create and test a PostgreSQL backup. For example, as the game owner use `pg_dump -Fc -d swg -f swg.dump` and restore into an empty scratch database using `pg_restore --exit-on-error --no-owner -d swg_check swg.dump`. Keep private backups outside the checkout. Run `ant start` on an isolated network. Test known accounts and compare [persistent character state](../../src/game/server/database/postgresql/tests/capture_character_state.sql) across a stop, restart and reconnect.

Before allowing new writes, rollback means stopping the PostgreSQL server and returning to the preserved Oracle installation with its matching chat backup. Later player progress does not replicate back to Oracle.
