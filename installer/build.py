"""Native installation, retry and update. Builds complete before any world writes."""
from contextlib import contextmanager
import fcntl
import os
from pathlib import Path
import shutil
import subprocess
import sys

import config
import database
import install_profile
import migrate
import server


def settings():
    keys = config.KEYS + ("address", "interface", "pg_major", "db_password", "station_id_scheme",
                          "max_characters_per_account", "max_characters_per_cluster", "character_slots",
                          "java_home", "start_timeout", "stop_timeout", "compiler", "src_build_type", "nproc",
                          "oracle_home", "oracle_include")
    s = {key: os.environ.get("SWG_" + key.upper(), "") for key in keys}
    s["db_backend"] = s["db_backend"].upper()
    if s["db_backend"] not in ("ORACLE", "POSTGRESQL"):
        raise ValueError("Expected ORACLE or POSTGRESQL")
    return s


def ant(s, *targets):
    args = ["ant"]
    for key in ("db_backend", "compiler", "src_build_type", "bits", "nproc"):
        if s[key]:
            args.append("-D{}={}".format(key, s[key]))
    for key in ("java_home", "oracle_home", "oracle_include"):
        if s[key]:
            args.append("-D{}.{}={}".format(key, s["bits"], s[key]))
    subprocess.check_call(args + list(targets))


def validate_outputs():
    # Some versions of the legacy tools return success without producing output.
    missing = []
    counts = dict.fromkeys((".tpf", ".mif", ".tab"), 0)
    for root, _, files in os.walk("dsrc"):
        for name in files:
            base, suffix = os.path.splitext(name)
            if suffix not in counts or name in ("asset_customization_manager.mif",
                                                "object_template_crc_string_table.tab",
                                                "quest_crc_string_table.tab"):
                continue
            counts[suffix] += 1
            output = Path("data") / os.path.relpath(root, "dsrc") / (base + ".iff")
            if not output.is_file():
                missing.append(str(output))
                continue
            compiled = output.stat()
            # Ant allows a one-second timestamp difference on Linux.
            if not compiled.st_size or compiled.st_mtime + 1 < (Path(root) / name).stat().st_mtime:
                missing.append(str(output))
    if missing or not all(counts.values()):
        raise ValueError("Missing, stale or empty compiled data files ({}). Check {}. Example: {}".format(
            len(missing), counts, missing[:3]))
    print("Validated compiled data for", counts)


def check_tools(s):
    tools = ["git", "cmake", "make", "cpp", "perl", "ant"]
    tools += ["psql"] if s["db_backend"] == "POSTGRESQL" else ["sqlplus"]
    for name in tools:
        if not shutil.which(name):
            raise ValueError("Required program is missing: " + name)
    if not (Path(s["java_home"]) / "bin/javac").is_file():
        raise ValueError("Set java_home.{} to the installed JDK in local.properties".format(s["bits"]))
    if s["db_backend"] == "POSTGRESQL" and not (database.PG / "manage.sh").is_file():
        raise ValueError("The selected src branch lacks PostgreSQL support. Use the matching postgresql branch.")


@contextmanager
def previous_build():
    # Protect the previous binaries and generated assets. Never copy, delete,
    # or roll back a live database. SQL migrations need an independent backup.
    backup = Path(".swg/previous")
    if backup.exists():
        raise ValueError("An interrupted build left .swg/previous. Recover or move that backup before retrying.")
    paths = [p for p in (Path("build/bin"), Path("data"), database.TEMPLATES, Path("chat/stationchat"),
                         config.STATE, *(config.CONFIG / f for f in config.FILES)) if p.exists()]
    backup.mkdir(mode=0o700)
    try:
        for path in paths:
            if path.is_symlink():
                raise ValueError("Cannot back up a redirected build path: " + str(path))
            (backup / path).parent.mkdir(parents=True, exist_ok=True)
            subprocess.check_call(["cp", "-a", "--reflink=auto", str(path), str(backup / path)])
    except BaseException:
        shutil.rmtree(str(backup))
        raise
    try:
        yield
    except BaseException:
        print("Restoring the previous files. Check database logs before restarting.", file=sys.stderr)
        for path in paths:
            if path.is_dir():
                (backup / "failed" / path).parent.mkdir(parents=True, exist_ok=True)
                path.rename(backup / "failed" / path)
            (backup / path).replace(path)
        raise
    finally:
        if not any((backup / p).exists() for p in paths) or sys.exc_info()[0] is None:
            shutil.rmtree(str(backup))


def deploy(s, operation):
    server.require_stopped()
    check_tools(s)
    files = config.render(s)
    pending = config.PENDING
    new = not install_profile.established() or (pending.exists() and not config.STATE.exists())
    if operation == "prepare_migration":
        if (s["db_backend"] != "POSTGRESQL" or config.STATE.exists() or pending.exists() or
                (not new and not migrate.PROFILE.exists())):
            raise ValueError("Prepare a separate PostgreSQL installation for migration")
        if not database.preflight(s, allow_empty=True):
            raise ValueError("Migration requires an empty destination")
        config.save(s, migrate.PROFILE)
        if migrate.RECEIPT.exists():
            migrate.RECEIPT.unlink()
    else:
        fresh = database.preflight(s, allow_empty=operation == "install" and new)
        if fresh:
            config.save(s, pending)
        else:
            # A new checkout can be aimed at an old world. Never silently
            # provision empty chat alongside an existing database.
            server.check_chat()
    with previous_build():
        ant(s, "build_only")
        server.check_chat()
        config.publish(files)
        ant(s, "create_symlinks")
        if operation == "prepare_migration":
            print("Prepared the game files. The destination database is untouched.")
            return
        database.deploy(s, fresh)
        config.save(s)
        if pending.exists():
            pending.unlink()


def execute(action):
    if action == "validate_outputs":
        validate_outputs()
        return
    if action == "stopped":
        server.require_stopped()
        return
    s = settings()
    if action == "check_build":
        config.validate(s)
        return
    if s["db_backend"] == "POSTGRESQL" and Path("/etc/swg/vm.properties").exists():
        # Desktop launchers need not source /etc/profile.d.
        os.environ["PATH"] = "/usr/lib/postgresql19/bin:" + os.environ["PATH"]
        os.environ.setdefault("PGHOST", "/run/postgresql")
        if not config.TUMBLEWEED_SNAPSHOT.is_file():
            # Existing Leap appliances staged GCC and some client headers here.
            os.environ["PATH"] = "/opt/swg/bin:" + os.environ["PATH"]
            os.environ.setdefault("CMAKE_PREFIX_PATH", "/opt/swg")
    if action == "stop":
        server.stop(int(s["stop_timeout"]))
        return
    if Path(".swg/previous").exists():
        raise ValueError("Recover the interrupted build in .swg/previous before modifying or launching this world")
    if action == "start" and config.PENDING.exists() and not config.STATE.exists():
        raise ValueError("Installation is incomplete. Finish ant swg before starting the game.")
    if action == "update_configs":
        config.publish(config.render(s))
        return
    config.validate(s)
    if action.startswith("migrate_"):
        migrate.transfer(s, action)
        return
    if migrate.PROFILE.exists() and action != "prepare_migration":
        raise ValueError("This checkout is reserved for migration. Run ant migrate_check, then ant migrate_commit.")
    if action in ("install", "update", "prepare_migration"):
        deploy(s, action)
    elif action == "start":
        server.require_stopped()
        files = config.render(s)
        server.check_chat()
        if s["db_backend"] == "POSTGRESQL":
            database.action(s, "postgres_boot")
        else:
            database.preflight(s)
            database.station_ids(s)
        config.publish(files)
        config.save(s)
        return server.start(s)
    else:
        server.require_stopped()
        database.action(s, action)


if __name__ == "__main__":
    try:
        os.umask(0o077)
        Path(".swg").mkdir(mode=0o700, exist_ok=True)
        with open(".swg/lock", "a") as lock:
            if sys.argv[1] not in ("check_build", "validate_outputs", "stopped"):
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            launched = execute(sys.argv[1])
        # Release the installer lock while waiting so ant stop still works.
        if launched:
            server.wait_ready(*launched)
    except BlockingIOError:
        sys.exit("Another SWG installation or server operation is active")
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit("SWG: " + str(error))
