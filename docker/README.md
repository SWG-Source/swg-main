# Oracle servers in Docker

Use the [prebuilt PostgreSQL 19 server](PREBUILT.md) for a new installation. This page covers the original Oracle project. It runs Oracle Database Free 23 in `oracle` and the 64-bit game cluster in `swg`. The original project and `oradata` volume stay in place. An [Oracle migration](POSTGRESQL.md#optional-oracle-migration) is optional.

**Before any rebuild or container replacement, [back up Station Chat](#preserve-oracle-chat-before-replacing-a-container).** The original container holds SQLite mail and chat data outside Oracle.

You don't need to install Oracle, Java, CMake or a compiler yourself. Everything is built inside the image.

## What you need

- A 64-bit Linux machine (or WSL2 / Docker Desktop) with **Docker** and **Docker Compose**.
- About **25 GB** of free disk space and **8 GB** of RAM. More cores make the build faster.
- The SWG game client on the PC you play from.

## Start it

1. Get this folder:

   ```
   git clone https://github.com/SWG-Source/swg-main.git
   cd swg-main/docker
   ```

2. Tell it which address your game client will connect to. This is the IP of the machine running Docker as your PC sees it, for example `192.168.1.50` on a home network:

   ```
   cp .env.example .env
   nano .env          # set SWG_PUBLIC_IP
   ```

3. Build and start:

   ```
   docker compose up -d --build
   ```

   The first build compiles the whole server and takes a while (roughly 20 to 60 minutes, depending on the machine). Later starts take seconds.

4. Watch it start:

   ```
   docker compose logs -f swg
   ```

   The first start creates the database, which takes a few more minutes. The server is ready once the game servers have started; with every planet loaded that takes several minutes.

5. In the game client's `login.cfg`, set the login server to your `SWG_PUBLIC_IP`, port `44453`, and log in.

## Everyday use

| To... | Run |
| --- | --- |
| Stop the server (saves first, about a minute) | `docker compose stop` |
| Start it again | `docker compose start` |
| Follow the logs | `docker compose logs -f swg` |
| Rebuild after chat has been moved to a volume | `docker compose build --no-cache swg && docker compose up -d` |

Retain the named volumes. Removing them deletes the data. Normal stop and start keep the same container.

## Preserve Oracle chat before replacing a container

Run these steps **in the original `docker` directory**, with its original Compose project name. A rebuild, `down` or container recreation can remove chat from the original container. If you have already lost it, recover from a backup before proceeding.

1. Stop the game and confirm `Cluster saved and stopped` in the logs. Back up Oracle separately. Keep copies of the old image, `.env` and game settings.
2. Copy the stopped container's entire chat directory including any SQLite journal files. Make a self-contained backup with the SQLite CLI on the host.

```sh
docker compose stop swg
docker compose logs --tail=20 swg
umask 077
backup=$(mktemp -d "$HOME/swg-oracle-backup.XXXXXXXX")
docker compose cp swg:/swg-main/chat/var/stationapi "$backup/stationapi"
sqlite3 "$backup/stationapi/stationchat.db" ".backup '$backup/chat.db'"
sqlite3 "file:$backup/chat.db?mode=ro" 'pragma quick_check; select count(*) from persistent_message;'
```

3. Verify `ok` and the expected message count. For migration, keep the original game stopped and use `chat.db` with the [PostgreSQL instructions](POSTGRESQL.md#optional-oracle-migration). If staying on Oracle, the optional overlay below adds persistent chat to your existing project. Run the one-off restore **before** recreating the game. It refuses to overwrite existing chat.

```sh
docker compose build --no-cache swg
docker compose -f docker-compose.yml -f docker-compose.chat.yml run --rm --no-deps -T swg bash /entrypoint.sh restore-chat < "$backup/chat.db"
```

4. After the restore succeeds, set `COMPOSE_FILE=docker-compose.yml:docker-compose.chat.yml` in the project's `.env` on Linux, or include both files on **every** future command. Preserve any existing overrides. Check `docker compose config --quiet`, then `docker compose up -d`. Confirm that a known account can read its original mail after restarting. The overlay requires both the restored chat database and an existing Oracle world on every boot. Keep `oradata` and `chatdata` backed up together.

## Settings

Put these in `.env`:

| Setting | Meaning | Default |
| --- | --- | --- |
| `SWG_PUBLIC_IP` | Address game clients connect to. The game ports are only published on this address. | (required) |
| `MAKE_JOBS` | Parallel compile jobs. Set it to your number of CPU cores. | `8` |
| `SWG_MAIN_REF` | swg-main branch, tag or commit to build. | `master` |
| `DSRC_BRANCH` | Optional remote branch in `dsrc` for scripts and game data. | Inherit `dsrc_branch` |
| `SERVERDATA_BRANCH` | Optional remote branch in `serverdata` for server assets. | Inherit `serverdata_branch` |
| `SWG_STOP_TIMEOUT` | Seconds a stop may take to save before the remaining servers are killed. Keep it under `stop_grace_period` (5 minutes) in `docker-compose.yml`. | `240` |

Leave the two data branches blank to use the selected swg-main revision's
`build.properties` settings (both `master` on the default branch). Set either
or both to a branch name such as `feature/example` to test its remote tip.
An unknown branch fails the build. If the branch moves, run
`docker compose build --no-cache swg` to pick up the new commit.

The build settings themselves (64-bit, compiler, library paths, database connection) are in `swg.properties`.

## What happens on each start

- The server config is pointed at the container's own address, and clients are told to use `SWG_PUBLIC_IP`.
- Empty Oracle databases get a schema, cluster entry, templates and the `gcc32` station ID rule.
- On every start `ant update_database` checks for outstanding updates. An unlabelled database with insufficient account evidence needs a confirmed rule before the update can proceed. See the [station ID guide](../src/game/server/database/tools/station_id_scheme/README.md).
- The chat server, login server and the rest of the cluster start.

If an older unlabelled world stops at the evidence check, keep the game stopped and verify the original rule from server history first. For a confirmed `gcc64` installation use `docker compose run --rm --no-deps -T swg ant -Dstation_id_scheme=gcc64 update_database` with the original project settings and the database running. Use `gcc32` only for a confirmed 32-bit rule. The executable architecture alone does not determine this choice. Restart the game after a successful update.

## What happens on stop

`docker compose stop` shuts the cluster down the normal way, so the world is saved: players get the shutdown warnings, the database runs a final save, and the servers stop. It takes about a minute, and the log ends with `Cluster saved and stopped`. If it takes longer than `SWG_STOP_TIMEOUT`, the remaining servers are killed.

## Using an existing database

This setup creates a new database. To move an existing server's data in, import it into the `oracle` container and make sure its station id scheme is recorded before the first start. See `src/game/server/database/tools/station_id_scheme/README.md` and the [Building The 64-bit Server](https://github.com/SWG-Source/swg-main/wiki/Building-The-64-bit-Server) wiki page.

## Toolchain

Ubuntu 18.04, GCC 7.5, CMake 3.17, OpenJDK 11 (64-bit), Oracle Instant Client 21 (64-bit), Oracle Database Free 23. The exact revisions built are written to `/swg-main/BUILD-REVISIONS.txt` inside the image.

Oracle Instant Client and Oracle Database Free are downloaded from Oracle under Oracle's own license terms.

Based on [tekaohswg/swg-docker](https://github.com/tekaohswg/swg-docker), which builds the 32-bit server.
