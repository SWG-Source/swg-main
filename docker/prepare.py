"""Standalone Compose initialization and per-container game configuration."""
import ipaddress
import os
from pathlib import Path
import re
import secrets
import shutil
import sys


def create(path, data, uid):
    # No overwrites, including on concurrent or interrupted first runs.
    with path.open("xb") as f:
        f.write(data)
        f.flush()
        os.fchmod(f.fileno(), 0o600)
        os.fchown(f.fileno(), uid, uid)
        os.fsync(f.fileno())


def prepare(pgdata, pginit, game, templates):
    """Only this offline step can see both credentials. Database files are read-only."""
    admin = pginit / ".admin"
    sql = pginit / "10-swg.sql"
    login = game / ".pgpass"
    chat = game / "stationchat.db"
    release = game / ".release"
    version = pgdata / "19/docker/PG_VERSION"

    if all(not any(directory.iterdir()) for directory in (pgdata, pginit, game)):
        # The official bookworm image runs its init SQL as postgres (999).
        # The game only gets the unprivileged swg role via libpq's password file.
        password = secrets.token_hex(32).encode()
        create(admin, secrets.token_hex(32).encode() + b"\n", 0)
        create(sql, b"\\setenv SWG_PG_PASSWORD " + password + b"\n" +
               (templates / "postgresql-init.sql").read_bytes(), 999)
        create(login, b"postgres:5432:swg:swg:" + password + b"\n", 10001)
        create(chat, (templates / "stationchat.db").read_bytes(), 10001)
        create(release, b"pending\n", 10001)
        os.chown(game, 10001, 10001)
        os.chmod(game, 0o700)
        print("Prepared a new SWG installation.")
        return

    for path in (admin, sql, login, chat, release):
        if path.is_symlink() or not path.is_file() or not path.stat().st_size:
            sys.exit(f"Missing or invalid {path}. Restore the matching SWG volumes before starting.")
    password = re.fullmatch(rb"postgres:5432:swg:swg:([0-9a-f]{64})\n", login.read_bytes())
    if not password or not sql.read_bytes().startswith(b"\\setenv SWG_PG_PASSWORD " + password[1] + b"\n"):
        sys.exit("Mismatched game and pginit volumes. Restore the original set.")
    if not any(pgdata.iterdir()) and release.read_bytes() == b"pending\n":
        print("Resuming first start before PostgreSQL initialization.")
        return
    versions = [pgdata / "PG_VERSION", pgdata / "data/PG_VERSION", *pgdata.glob("*/docker/PG_VERSION")]
    if (any(path.exists() and path != version for path in versions)
            or not version.is_file() or version.is_symlink() or version.read_bytes().strip() != b"19"):
        sys.exit("Missing or incompatible PostgreSQL 19 data. Restore pgdata before starting.")
    print("Using existing SWG volumes.")


def configure(templates, target):
    """Restore pristine configs on every start, including after a container IP change."""
    ip = ipaddress.IPv4Address(os.environ["SWG_PUBLIC_IP"])
    if ip.is_unspecified or ip.is_multicast:
        sys.exit("SWG_PUBLIC_IP must be a specific local IPv4 address.")
    if not re.fullmatch(r"[\w.$# -]+", os.environ["SWG_CLUSTER"]):
        sys.exit("Invalid SWG_CLUSTER.")
    for path in templates.glob("*.cfg"):
        shutil.copyfile(path, target / path.name)
    selection = os.environ.get("SWG_PLANETS", "all")
    if selection == "all":
        return
    cfg = target / "localOptions.cfg"
    lines = cfg.read_text().splitlines(keepends=True)
    enabled = {line.strip().split("=", 1)[1] for line in lines if line.startswith("startPlanet=")}
    planets = {name.strip() for name in selection.split(",")}
    if not planets.issubset(enabled):
        sys.exit("Unknown or disabled SWG_PLANETS selection. Choose all or a subset of " +
                 ", ".join(sorted(enabled)))
    cfg.write_text("".join(
        "#" + line if line.startswith("startPlanet=") and line.strip().split("=", 1)[1] not in planets else line
        for line in lines))
    print("Enabled planets: " + ", ".join(sorted(planets)))


if __name__ == "__main__":
    os.umask(0o077)
    templates = Path("/config-templates")
    if sys.argv[1:] == ["configure"]:
        configure(templates, Path("exe/linux"))
    elif not sys.argv[1:]:
        prepare(Path("/pgdata"), Path("/pginit"), Path("/state"), templates)
    else:
        sys.exit("Usage: prepare.py [configure]")
