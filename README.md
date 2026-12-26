# SWG Source

## Run a new server

New installations on the openSUSE Tumbleweed VM use **PostgreSQL 19 and a 64-bit server**. The [Docker game build](docker/POSTGRESQL.md#tumbleweed-builds) follows Tumbleweed too. Check the [VM sizing notes](docs/postgresql/INSTALL.md#fresh-installation) before starting all 37 zones. Log in as `swg` and run these commands from your home directory or `~/swg-main`.

```sh
ant swg
ant start
```

The installer fetches missing repositories, compiles the server, chat and game data, then creates the world. The VM menu shortcut **Install SWG Server** also handles the initial checkout. See [installation and image preparation](docs/postgresql/INSTALL.md) for the VM recipe and other hosts. The [release checklist](docs/postgresql/INSTALL_READINESS.md) tracks validation before distribution. For a new Docker server, run [`docker/postgresql.sh install`](docker/POSTGRESQL.md) from the checkout root.

## Keep an existing world

Oracle and PostgreSQL installations stay on their existing database and architecture. Read the [first update and backup instructions](docs/postgresql/INSTALL.md#updating-an-existing-installation) before replacing the old Ant scripts. After upgrading the installer, use `ant stop`, `ant update_swg` and `ant start`. The [Oracle migration](docs/postgresql/INSTALL.md#optional-oracle-migration) is optional and runs in a separate installation.

The [original VM guide](https://github.com/SWG-Source/swg-main/wiki/Initial-Setup-Of-The-Virtual-Machine-VM-version-3.0-%28%22Irish%22%29) covers the older Oracle appliance. The original [Docker Compose project](docker/README.md) also uses Oracle.

During review, the `postgresql` branch selects the matching [server source](https://github.com/SWG-Source/src/compare/master...postgresql) and [config](https://github.com/SWG-Source/configs/compare/master...postgresql) branches. See the [Wiki](https://github.com/SWG-Source/swg-main/wiki) and [community Discord](https://discord.gg/Va8e6n8) for more help.
