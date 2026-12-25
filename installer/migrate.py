"""Opt-in, offline Oracle transfer. Never called from install, start, or update."""
import hashlib
import json
from contextlib import closing
import os
from pathlib import Path
import subprocess
import sys

import config
import database
import server

PROFILE = config.MIGRATION
COMMITTED = Path(".swg/committed.json")
RECEIPT = Path(".swg/rehearsal")
CANDIDATE = server.CHAT.with_suffix(".migration")


def import_python():
    if os.environ.get("SWG_IMPORT_PYTHON"):
        return os.environ["SWG_IMPORT_PYTHON"]
    directory = Path(".swg/import")
    python = str(directory / "bin/python")
    if not (directory / "ready").exists():
        subprocess.check_call([sys.executable, "-m", "venv", str(directory)])
        subprocess.check_call([python, "-m", "pip", "install", "-r", str(database.PG / "import-requirements.txt")])
        (directory / "ready").touch()
    return python


def digest(path):
    checksum = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(chunk)
    return checksum.hexdigest()


def stage_chat():
    source = os.environ.get("SWG_CHAT_BACKUP")
    if not source:
        if CANDIDATE.exists():
            CANDIDATE.unlink()
        if os.environ.get("SWG_NO_CHAT") == "yes":
            return
        raise ValueError("Set SWG_CHAT_BACKUP to a stopped Station Chat backup or SWG_NO_CHAT=yes for a world without chat")
    original = Path(source).expanduser().resolve()
    server.check_chat(original)
    if original in (CANDIDATE.resolve(), server.CHAT.resolve()):
        raise ValueError("Use a separate SQLite backup of the original chat service")
    if digest(server.CHAT) != digest(Path("stationapi/extras/stationchat.db.dist")):
        raise ValueError("Destination chat has been modified. Start with an unused installation.")
    if CANDIDATE.exists():
        CANDIDATE.unlink()
    import sqlite3
    if not hasattr(sqlite3.Connection, "backup"):
        raise ValueError("Use Python 3.7 or later for SQLite backup support")
    with closing(sqlite3.connect(original.as_uri() + "?mode=ro", uri=True)) as src, \
            closing(sqlite3.connect(str(CANDIDATE))) as dest:
        src.backup(dest)
    server.check_chat(CANDIDATE)


def transfer(s, action):
    server.require_stopped()
    # A crash between writing the final profile and removing the migration
    # markers can leave both files. Only retry activation of the verified copy.
    if (s["db_backend"] != "POSTGRESQL" or not PROFILE.exists() or
            (config.STATE.exists() and action != "migrate_activate")):
        raise ValueError("Run ant prepare_migration on a separate, unused PostgreSQL installation first")
    target = [s[key] for key in config.KEYS] + [s["pg_major"], config.pg_host(s)]
    if action == "migrate_activate":
        if not COMMITTED.exists():
            raise ValueError("Activation requires a committed, verified transfer")
    else:
        if COMMITTED.exists():
            raise ValueError("This copy was already committed. Use ant migrate_activate.")
        if not database.TEMPLATES.is_file() or not Path("build/bin/stationIdScheme").is_file():
            raise ValueError("Run ant prepare_migration to completion first")
        server.check_chat()
        for key in ("SWG_ORACLE_DSN", "SWG_ORACLE_USER", "SWG_ORACLE_PASSWORD"):
            if not os.environ.get(key):
                raise ValueError("Set {} before migrating".format(key))
        if not database.preflight(s, allow_empty=True):
            raise ValueError("Migration requires an empty destination")
        # Bind the rehearsal to the same endpoints and cluster without saving credentials.
        identity = [os.environ["SWG_ORACLE_DSN"], os.environ["SWG_ORACLE_USER"],
                    target]
        expected = hashlib.sha256(json.dumps(identity).encode()).hexdigest()
        commit = action == "migrate_commit"
        if commit and (not RECEIPT.exists() or RECEIPT.read_text() != expected):
            raise ValueError("Rehearse this exact transfer first with ant migrate_check")
        if not commit and RECEIPT.exists():
            RECEIPT.unlink()
        if commit:
            stage_chat()
        command = [import_python(), str(database.PG / "import_oracle.py"), "--verify",
                   "--station-id-tool", "build/bin/stationIdScheme", "--cluster", s["cluster_name"]]
        if commit:
            command.append("--commit")
        subprocess.check_call(command, env=database.pg_environment(s))
        if not commit:
            config.write_file(RECEIPT, expected.encode())
            print("Verified rehearsal rolled back. Review results and stop all source writers before cutover.")
            return
        fingerprint = digest(CANDIDATE) if CANDIDATE.exists() else None
        config.write_file(COMMITTED, json.dumps({"target": target, "chat": fingerprint}).encode())
    # If activation was interrupted after commit, retry only this exact copy.
    record = json.loads(COMMITTED.read_text())
    if record["target"] != target:
        raise ValueError("This destination differs from the verified transfer")
    staged = CANDIDATE if CANDIDATE.exists() else server.CHAT
    server.check_chat(staged)
    if record["chat"] and digest(staged) != record["chat"]:
        raise ValueError("The transferred chat backup changed or is missing")
    if CANDIDATE.exists() and (not record["chat"] or
            digest(server.CHAT) != digest(Path("stationapi/extras/stationchat.db.dist"))):
        raise ValueError("Unexpected changes to destination chat. Preserve both files before retrying.")
    database.action(s, "postgres_boot")
    # Older worlds may not have entries for templates from this release.
    database.load_templates(s)
    if CANDIDATE.exists():
        CANDIDATE.replace(server.CHAT)
    config.save(s)
    for marker in (PROFILE, RECEIPT, COMMITTED):
        if marker.exists():
            marker.unlink()
    print("Copy ready. Keep Oracle stopped and intact. Check a known roster, inventory and mail before reopening.")
