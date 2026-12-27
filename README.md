# SWG Source

## Run a new server with Docker

[Download compose.yaml](https://github.com/SWG-Source/swg-main/releases/latest/download/compose.yaml) into an empty folder. From that folder run

```sh
docker compose up -d
```

Compose pulls the [compiled SWG server](https://github.com/orgs/SWG-Source/packages/container/swg) and PostgreSQL 19. It creates the network, private credentials, world and Station Chat storage on first start. You only need Docker with Compose and a compatible game client.

Follow `docker compose logs -f swg`. Once you see `Cluster swg is ready for players.`, connect to **127.0.0.1** on port **44453**. The development server binds to the local machine by default.

Allow **20 GiB or more** for all 37 zones on an x86-64 Docker host. For a smaller test world, save `SWG_PLANETS=corellia,tatooine` in a file named `.env` beside `compose.yaml` before starting. See [running the prebuilt server](docker/PREBUILT.md) for LAN play, saving, backups and updates.

## Build from source

To modify the server or game data, use the [Docker source build](docker/POSTGRESQL.md) or the VM installer below.

New installations on the openSUSE Tumbleweed VM use **PostgreSQL 19 and a 64-bit server**. The [Docker game build](docker/POSTGRESQL.md#tumbleweed-builds) follows Tumbleweed too. Check the [VM sizing notes](docs/postgresql/INSTALL.md#fresh-installation) before starting all 37 zones. Log in as `swg` and run these commands from your home directory or `~/swg-main`.

```sh
ant swg
ant start
```

The installer fetches missing repositories, compiles the server, chat and game data, then creates the world. The VM menu shortcut **Install SWG Server** also handles the initial checkout. See [installation and image preparation](docs/postgresql/INSTALL.md) for the VM recipe and other hosts. The [release checklist](docs/postgresql/INSTALL_READINESS.md) tracks validation before distribution.

## Keep an existing world

Oracle and PostgreSQL installations stay on their existing database and architecture. Read the [first update and backup instructions](docs/postgresql/INSTALL.md#updating-an-existing-installation) before replacing the old Ant scripts. After upgrading the installer, use `ant stop`, `ant update_swg` and `ant start`. The [Oracle migration](docs/postgresql/INSTALL.md#optional-oracle-migration) is optional and runs in a separate installation.

The [original VM guide](https://github.com/SWG-Source/swg-main/wiki/Initial-Setup-Of-The-Virtual-Machine-VM-version-3.0-%28%22Irish%22%29) covers the older Oracle appliance. The original [Docker Compose project](docker/README.md) also uses Oracle.

See the [Wiki](https://github.com/SWG-Source/swg-main/wiki) and [community Discord](https://discord.gg/Va8e6n8) for more help.
