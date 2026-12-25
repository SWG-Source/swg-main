"""Identify a legacy host before applying defaults. Never connect to a database here."""
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys


def architecture():
    server = Path("build/bin/SwgDatabaseServer")
    if server.is_file():
        with server.open("rb") as f:
            signature = f.read(5)
        if signature in (b"\x7fELF\x01", b"\x7fELF\x02"):
            return 32 if signature[-1] == 1 else 64
    cache = Path("build/CMakeCache.txt")
    if cache.is_file():
        text = cache.read_text(errors="replace")
        if re.search(r"^CMAKE_CXX_FLAGS:STRING=.*-m32\b", text, re.M):
            return 32
        if re.search(r"^CMAKE_CXX_FLAGS:STRING=", text, re.M) and os.uname().machine == "x86_64":
            return 64
    return None


def rendered():
    default = Path("exe/linux/default.cfg")
    return default.is_file() and bool(re.search(r"^databaseUID=(?!DBUSERNAME)[^\r\n]+",
                                                default.read_text(errors="replace"), re.M))


def established():
    return (Path(".swg/install.properties").exists() or rendered() or
            Path("chat/var/stationapi/stationchat.db").exists() or
            Path("build/bin/SwgDatabaseServer").exists())


def select(targets):
    # Old appliances can be freshly cloned, with no local.properties.
    # Only choose the new defaults during explicit first-time setup.
    if not established() and not Path("build/CMakeCache.txt").exists():
        if ("prepare_migration" in targets or Path("/etc/swg/vm.properties").exists() or
                ("swg" in targets and not (shutil.which("sqlplus") or Path("/usr/lib/oracle").exists()))):
            return "fresh"
    return "legacy{}".format(architecture() or 32)


def address(interface=""):
    """Use the local IPv4 address on a VM with or without a DNS entry."""
    if not interface:
        try:
            ip = socket.gethostbyname(socket.gethostname())
            if ip != "0.0.0.0" and not ip.startswith("127."):
                return ip
        except OSError:
            pass
    if shutil.which("ip"):
        command = ["ip", "-o", "-4", "addr", "show"]
        if interface:
            command += ["dev", interface]
        for line in subprocess.check_output(command).decode().splitlines():
            parts = line.split()
            if len(parts) > 3 and (interface or "scope global" in line):
                return parts[3].split("/")[0]
    if interface:
        sys.exit("No IPv4 address found on " + interface)
    return "127.0.0.1"


def legacy_defaults():
    """Recognize a pre-installer DSN, including the old hard-coded local Oracle service."""
    if not rendered() or any(Path(".swg", name + ".properties").exists()
                             for name in ("install", "pending", "migration")):
        return {}
    lines = Path("exe/linux/default.cfg").read_text(errors="replace").splitlines()
    values = {}
    for key in ("DSN", "databaseUID", "clusterName"):
        found = {line.split("=", 1)[1] for line in lines if line.startswith(key + "=")}
        if len(found) != 1:
            return {}
        values[key] = found.pop()
    # Only emit the small allowlist of non-secret, single-line settings.
    # config.render checks both copies and the protocol before deployment.
    result = {}
    pg = re.fullmatch(r"postgresql://([\w.-]*):(\d+)/([\w.$#-]+)", values["DSN"])
    oracle = re.fullmatch(r"//([\w.-]+(?::\d+)?)/([\w.$#-]+)", values["DSN"])
    if pg:
        result.update(db_backend="POSTGRESQL", dbip=pg[1], pg_port=pg[2], db_service=pg[3])
    elif oracle:
        result.update(db_backend="ORACLE", dbip=oracle[1], db_service=oracle[2])
    else:
        return {}
    for field, name in (("databaseUID", "db_username"), ("clusterName", "cluster_name")):
        if re.fullmatch(r"[\w.$# -]+", values[field]):
            result[name] = values[field]
    return result


if __name__ == "__main__":
    print("install.profile=" + select(sys.argv[1].split(",")))
    if sys.argv[1] != "stop":
        print("ADDR4=" + address(sys.argv[2]))
    for name, value in legacy_defaults().items():
        print(name + "=" + value)
