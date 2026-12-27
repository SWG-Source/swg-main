# Run the prebuilt SWG server

Use this guide for a **new world**. Keep an existing [source build](POSTGRESQL.md) or [Oracle project](README.md) on its original volumes. The prebuilt server uses the separate Compose project `swg-server`.

## Start

On an x86-64 host with Docker and Compose v2 or newer, put [compose.yaml](https://github.com/SWG-Source/swg-main/releases/latest/download/compose.yaml) in an empty directory. For example, in a shell with curl run

```sh
mkdir swg-server
cd swg-server
curl -fL -o compose.yaml https://github.com/SWG-Source/swg-main/releases/latest/download/compose.yaml
docker compose up -d
```

The image targets Linux AMD64 with x86-64-v2 and AES instructions. For the default 37 zones, allow **20 GiB or more** for Docker plus memory for your host and game client. On an 8 GiB test host, put `SWG_PLANETS=corellia,tatooine` in `.env` next to `compose.yaml` **before** starting. See [world sizing](../docs/postgresql/INSTALL.md#fresh-installation).

Run `docker compose logs -f swg` and wait for `Cluster swg is ready for players.` before connecting your game client to **127.0.0.1** on port **44453**. The client is installed separately. Ctrl+C exits the log viewer. You can also run plain `docker compose up` to stay attached and use Ctrl+C to stop the server.

## What Compose manages

- `setup` runs briefly with networking disabled. It uses the same SWG image as the game. On a new installation it generates separate random passwords for PostgreSQL administration and the game account, and prepares Station Chat. An exit code of 0 is normal.
- `postgres` runs the official `postgres:19-bookworm` image on the project's private network. Port 5432 stays inside Docker. You can leave a host PostgreSQL installation alone.
- `swg` runs as an unprivileged user after PostgreSQL is ready. It creates the world on first start, loads the compiled templates, then runs Station Chat and the game cluster. The health check waits for LoginServer to report player readiness.

The [Compose file](../compose.yaml) pulls `ghcr.io/swg-source/swg:pg19`. The server, Java scripts, templates and data tables are already compiled. To modify them, use the [source build](POSTGRESQL.md).

## Optional settings

The defaults work without an environment file. To play over a **trusted LAN**, set the actual IPv4 address of the Docker host in `.env`. For example, if the host owns `10.0.0.220`, use

```dotenv
SWG_PUBLIC_IP=10.0.0.220
```

Run `docker compose up -d` after editing settings. Clients should use that same address. Compose binds TCP and UDP ports 44451–44453 and 44462–44464 to it. The supplied development configuration grants administrator access. Keep these ports off the public internet.

| Setting | Default | Purpose |
| --- | --- | --- |
| `SWG_PUBLIC_IP` | `127.0.0.1` | Host address to publish and advertise to clients |
| `SWG_PLANETS` | `all` | All enabled zones or a comma-separated subset from [localOptions.cfg](https://github.com/SWG-Source/configs/blob/50866e4b79dff7defd871294ded377f73eb1989d/linux/localOptions.cfg) |
| `SWG_CLUSTER` | `swg` | Choose once when creating the world. Keep the same value when restarting or restoring. |
| `SWG_IMAGE` | `ghcr.io/swg-source/swg:pg19` | Set a specific published version tag or digest to pin the game image. |

## Save, back up and update

Keep the project name and **all three volumes** together. `pgdata` holds the world, `game` holds Station Chat, the game login and the installed revision, and `pginit` holds the original database credentials. Keep the volumes and any backups private. **`docker compose down -v` deletes the world and chat.**

Stop the game and verify the last save before stopping the database.

```sh
docker compose stop swg
docker compose logs --tail=30 swg
```

Look for `Cluster saved and stopped`. If shutdown timed out, investigate the last save before updating. After a clean save, take a cold backup with PostgreSQL stopped. In a POSIX shell run

```sh
docker compose stop postgres
umask 077
backup="swg-$(date -u +%Y%m%dT%H%M%SZ).tar"
docker image inspect --format '{{index .RepoDigests 0}}' "$(docker compose images -q swg)" > "$backup.image" &&
docker compose run --rm --no-deps -T setup tar -C / -cpf - pgdata pginit state > "$backup" &&
  tar -tf "$backup" > /dev/null
```

Keep the archive, its `.image` file, a copy of `compose.yaml` and any `.env` together off the host. The `.image` file records the exact SWG image digest, even after the `pg19` tag moves. To resume, run `docker compose up -d`. To update after backing up, run

```sh
docker compose pull
docker compose up -d
```

A new server revision checks the existing world and applies the matching database and template updates before launch. Keep PostgreSQL on major version 19. To roll back, restore the matching backup and image together.

### Restore into a separate project

Use an **unused** project name and the original game image. The example assumes `swg-restore` is unused. Set `backup` to the path of a trusted archive made above and stop any server using the same ports. In the directory containing the saved Compose file and settings, run

```sh
export COMPOSE_PROJECT_NAME=swg-restore
test -s "$backup.image" &&
SWG_IMAGE=$(cat "$backup.image") &&
export SWG_IMAGE &&
docker compose create --no-recreate &&
image=$(docker compose images -q swg) &&
docker run --rm -i --network none --user 0:0 \
  -v "${COMPOSE_PROJECT_NAME}_pgdata:/pgdata" -v "${COMPOSE_PROJECT_NAME}_pginit:/pginit" \
  -v "${COMPOSE_PROJECT_NAME}_game:/state" "$image" bash -ec '
    for dir in /pgdata /pginit /state; do
      test -z "$(ls -A "$dir")" || { echo "Refusing to overwrite $dir" >&2; exit 1; }
    done
    exec tar -C / -xpf -' < "$backup" &&
docker compose up -d
```

Confirm a known character and chat history before switching over. Keep using the restored project name on subsequent runs. If setup reports a missing or mismatched volume, check the project name and restore the complete set before starting again.

## Publish a release

Maintainers tag the reviewed parent commit as `server-vYYYY.MM.DD` (with an optional patch suffix) and push the tag. The [release workflow](../.github/workflows/publish-server.yml) checks out the pinned submodules, builds the portable image, then starts, saves, reopens and tests an update on a disposable two-zone world. Only a passing image is pushed to GHCR as `sha-<commit>`, `vYYYY.MM.DD`, `pg19` and `latest`.

On first publication, make the [package](https://github.com/SWG-Source/swg-main/pkgs/container/swg) public and confirm an anonymous pull. Attach the tagged `compose.yaml` to the GitHub release as `compose.yaml` so the download link continues to serve the tested file.
