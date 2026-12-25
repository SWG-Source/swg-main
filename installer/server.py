"""Start and stop only the processes running binaries from this checkout."""
from contextlib import closing
import os
from pathlib import Path
import signal
import subprocess
import time

import config

ROOT = Path.cwd()
CHAT = Path("chat/var/stationapi/stationchat.db")
RUN = Path("exe/linux")
SHUTDOWN = RUN / ".shutdown"
CONTROL = {"LoginServer", "TaskManager", "stationchat"}


def processes():
    result = {}
    binaries = (ROOT / "build/bin").resolve()
    for item in Path("/proc").iterdir():
        if not item.name.isdigit():
            continue
        try:
            exe = Path(os.readlink(str(item / "exe")).replace(" (deleted)", ""))
        except OSError:
            continue
        if exe.parent == binaries or exe == ROOT / "chat/stationchat":
            result[int(item.name)] = exe.name
    return result


def require_stopped():
    if processes():
        raise ValueError("This installation is running. Use ant stop and wait for the final save first.")


def check_chat(path=CHAT):
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError("Missing Station Chat database. Restore chat before starting.")
    # The old openSUSE VM ships Python 3.6 without its optional sqlite3
    # module. Keep that VM usable with the same libsqlite3 used by chat.
    query = ("select count(*) from sqlite_master where type='table' "
             "and name in ('avatar', 'room', 'persistent_message')")
    try:
        import sqlite3
    except ImportError:
        return check_chat_library(path, query)
    try:
        with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db, db:
            if db.execute("pragma quick_check").fetchall() != [("ok",)] or db.execute(query).fetchone() != (3,):
                raise ValueError("Invalid Station Chat database")
    except sqlite3.Error as error:
        raise ValueError("Invalid Station Chat database: " + str(error))


def check_chat_library(path, query):
    import ctypes as c
    db = c.c_void_p()
    sqlite = c.CDLL("libsqlite3.so.0")
    answers = []

    @c.CFUNCTYPE(c.c_int, c.c_void_p, c.c_int, c.POINTER(c.c_char_p), c.POINTER(c.c_char_p))
    def collect(context, count, values, names):
        answers.append(values[0])
        return 0

    try:
        # SQLITE_OPEN_READONLY = 1. Neither check may create or repair a file.
        sql = ("pragma quick_check; " + query).encode()
        if (sqlite.sqlite3_open_v2(os.fsencode(str(path)), c.byref(db), 1, None) or
                sqlite.sqlite3_exec(db, sql, collect, None, None) or answers != [b"ok", b"3"]):
            raise ValueError("Invalid Station Chat database")
    finally:
        if db:
            sqlite.sqlite3_close(db)


def stop(timeout):
    active = processes()
    if not active:
        return
    if set(active.values()) - CONTROL:
        if "CentralServer" not in active.values():
            raise ValueError("Server processes still active without CentralServer. Check the shutdown logs.")
        print("Requesting a final world save.", flush=True)
        SHUTDOWN.write_text("1\n")
        deadline = time.monotonic() + timeout
        while set(processes().values()) - CONTROL:
            if time.monotonic() >= deadline:
                raise ValueError("Shutdown timed out. Inspect server logs before updating or backing up.")
            time.sleep(1)
    for pid, name in processes().items():
        if name in CONTROL:
            try:
                os.kill(pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
    for _ in range(30):
        if not processes():
            return
        time.sleep(1)
    raise ValueError("Processes are still running after the shutdown request")


def start(s):
    require_stopped()
    check_chat()
    logs = ROOT / ".swg"
    logs.mkdir(mode=0o700, exist_ok=True)
    env = os.environ.copy()
    env["JAVA_HOME"] = s["java_home"]
    # Use the same local address for TaskManager and its children as in nodes.cfg.
    # A public/NAT address must never become a local bind address.
    if config.interface(s["address"]):
        env["SWG_BIND_ADDRESS"] = s["address"]
    env["LD_LIBRARY_PATH"] = ":".join(filter(None, (s["java_home"] + "/lib/server",
                                                     s["java_home"] + "/lib", env.get("LD_LIBRARY_PATH"))))
    # Do not pass the installer's credentials to unrelated services.
    for variable in ("SWG_DB_PASSWORD", "SWG_ORACLE_PASSWORD", "DB_PASSWORD"):
        env.pop(variable, None)
    timeout = int(s["start_timeout"])
    if timeout < 0:
        raise ValueError("start_timeout must be zero or a positive number of seconds")
    login = logs / "login.log"
    offset = login.stat().st_size if login.exists() else 0
    if SHUTDOWN.exists():
        SHUTDOWN.unlink()
    children = []
    try:
        for name, directory, command in [
                ("chat", "chat", ["./stationchat"]),
                ("login", str(RUN), ["./bin/LoginServer", "--", "@servercommon.cfg"]),
                ("world", str(RUN), ["./bin/TaskManager", "--", "@servercommon.cfg"])]:
            with (logs / (name + ".log")).open("ab") as log:
                children.append(subprocess.Popen(command, cwd=directory, env=env,
                                                 start_new_session=True, stdin=subprocess.DEVNULL,
                                                 stdout=log, stderr=subprocess.STDOUT))
            time.sleep(4 if name == "login" else 1)
            if any(child.poll() is not None for child in children):
                raise ValueError("Startup failed. Check .swg/chat.log, .swg/login.log and .swg/world.log")
    except BaseException:
        stop(int(s["stop_timeout"]))
        raise
    return children, login, offset, s["cluster_name"], timeout


def wait_ready(children, login, offset, cluster, timeout):
    if not timeout:
        print("Server processes started. Check .swg/login.log for player readiness.")
        return
    print("Waiting for {} to accept players.".format(cluster), flush=True)
    message = "Cluster {} is ready for players.".format(cluster)
    deadline = time.monotonic() + timeout
    with login.open("rb") as log:
        log.seek(offset)
        while time.monotonic() < deadline:
            if any(child.poll() is not None for child in children):
                raise ValueError("A server exited. Check .swg/chat.log, .swg/login.log and .swg/world.log")
            for line in log:
                if message.encode() in line:
                    print(message)
                    return
            time.sleep(1)
    raise ValueError("Cluster readiness timed out. Check .swg/login.log and .swg/world.log. "
                     "Processes may still be running. Use ant stop before retrying.")
