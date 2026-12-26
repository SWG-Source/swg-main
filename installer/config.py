"""Render owned connection settings without replacing operator-managed configuration."""
import ipaddress
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from install_profile import architecture

STATE = Path(".swg/install.properties")
PENDING = Path(".swg/pending.properties")
MIGRATION = Path(".swg/migration.properties")
CONFIG = Path("exe/linux")
TUMBLEWEED_SNAPSHOT = Path("/etc/swg/tumbleweed-snapshot")
KEYS = ("db_backend", "bits", "dbip", "pg_port", "db_service", "db_username", "cluster_name")
FILES = ("default.cfg", "localOptions.cfg", "nodes.cfg", "servercommon.cfg")


def write_file(path, data, mode=0o600):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=str(path.parent), delete=False) as f:
        try:
            f.write(data)
            f.flush()
            os.fchmod(f.fileno(), mode)
            os.replace(f.name, str(path))
        except BaseException:
            os.unlink(f.name)
            raise


def previous():
    path = next((f for f in (STATE, PENDING, MIGRATION) if f.exists()), None)
    if path is None:
        return {}
    settings = {}
    for line in path.read_text().splitlines():
        key, sep, value = line.partition("=")
        if sep:
            settings[key.strip()] = value.strip()
    if not all(k in settings for k in KEYS):
        raise ValueError("Incomplete {}. Restore it from the installation backup.".format(path))
    return settings


def pg_host(settings):
    """Keep psql, the game and the optional importer on a single endpoint."""
    for key in ("PGHOSTADDR", "PGSERVICE"):
        if os.environ.get(key):
            raise ValueError("Unset {} before using the installer. Set dbip or a local PGHOST socket.".format(key))
    if settings["dbip"]:
        return settings["dbip"]
    host = os.environ.get("PGHOST", "")
    if host and (not host.startswith("/") or any(c in host for c in ",\r\n\\")):
        raise ValueError("A blank dbip requires a single local PostgreSQL socket. Check PGHOST.")
    return host


def validate(settings):
    old = previous()
    pg = settings["db_backend"] == "POSTGRESQL"
    if settings["bits"] not in ("32", "64") or (pg and settings["bits"] != "64"):
        raise ValueError("Select bits = 64 for PostgreSQL or bits = 32/64 for Oracle")
    for key in ("db_username", "db_service", "cluster_name"):
        if not re.fullmatch(r"[\w.$# -]+", settings[key]):
            raise ValueError("Invalid {}".format(key))
    host = r"[\w.-]*" if pg else r"[\w.-]+(?::[0-9]{1,5})?"
    if not re.fullmatch(host, settings["dbip"]):
        raise ValueError("Set dbip to a host name or address. Only a local PostgreSQL socket uses an empty dbip.")
    ipaddress.IPv4Address(settings["address"])
    if pg and not 1 <= int(settings["pg_port"]) <= 65535:
        raise ValueError("Invalid PostgreSQL port")
    if pg and settings["pg_major"] != "0" and int(settings["pg_major"]) < 14:
        raise ValueError("Set pg_major to the installed PostgreSQL version (14 or newer)")
    if pg:
        host = pg_host(settings)
        if "pg_socket" in old and old["pg_socket"] != host:
            raise ValueError("The PostgreSQL socket changed. Restore the original PGHOST before continuing.")
    for value in settings.values():
        if any(c in value for c in "\r\n\0"):
            raise ValueError("Invalid newline in an installation setting")
    for key in KEYS:
        if old and old[key] != settings[key] and (pg or key != "pg_port"):
            raise ValueError("{} differs from the saved installation. Use a separate checkout for migration.".format(key))
    cache = Path("build/CMakeCache.txt")
    if cache.is_file():
        match = re.search(r"^SWG_DATABASE:\w+=(\w+)", cache.read_text(errors="replace"), re.M)
        driver = match.group(1).upper() if match else "ORACLE"
        if driver != settings["db_backend"]:
            raise ValueError("The existing build uses {}. Use a separate build directory.".format(driver))
    bits = architecture()
    if bits and bits != int(settings["bits"]):
        raise ValueError("The existing build is {}-bit. Keep that architecture for this update.".format(bits))
    if pg and old.get("pg_major") and old["pg_major"] != settings["pg_major"]:
        raise ValueError("PostgreSQL major version changed. A major upgrade requires a separate database.")
    return old


def save(settings, path=STATE):
    keys = list(KEYS)
    if settings["db_backend"] == "POSTGRESQL":
        keys.append("pg_major")
        if settings["db_password"] == "@libpq":
            keys.append("db_password")
    data = "".join("{}={}\n".format(key, settings[key]) for key in keys)
    if settings["db_backend"] == "POSTGRESQL" and not settings["dbip"]:
        data += "pg_socket={}\n".format(pg_host(settings))
    for key in ("java_home", "oracle_home", "oracle_include"):
        if settings.get(key) and (key == "java_home" or settings["db_backend"] == "ORACLE"):
            value = settings[key]
            # Ant expands the VM's default before invoking us. Keep the
            # expression across JDK upgrades, and preserve explicit overrides.
            if (key == "java_home" and settings["db_backend"] == "POSTGRESQL"
                    and value == os.environ.get("SWG_ANT_JAVA_HOME") and TUMBLEWEED_SNAPSHOT.is_file()):
                data += "last_java_home={}\n".format(value)
                value = "${java.home}"
            data += "{}.{}={}\n".format(key, settings["bits"], value)
    data += "last_address={}\n".format(settings["address"])
    write_file(path, data.encode())


def interface(address):
    if shutil.which("ip"):
        for line in subprocess.check_output(["ip", "-o", "-4", "addr", "show"]).decode().splitlines():
            parts = line.split()
            if len(parts) > 3 and parts[3].split("/")[0] == address:
                return parts[1].split("@")[0]
    return None


def java_environment(value, current, previous):
    """Replace only template paths and paths generated for the previous JDK."""
    name, append, paths = value.partition("+=")
    if not append or name not in ("PATH", "LD_LIBRARY_PATH"):
        return value
    suffixes = ("/bin",) if name == "PATH" else ("/lib", "/lib/server")
    # Both VM 3.0.2 and VM 4.0 templates can be present during an update.
    homes = {"/usr/java", "/usr/lib64/jvm/java-25-openjdk-25"}
    if previous:
        homes.add(previous.rstrip("/"))
    owned = {home + suffix: current.rstrip("/") + suffix for home in homes for suffix in suffixes}
    return name + append + ":".join(owned.get(path, path) for path in paths.split(":"))


def render(settings):
    """Plan all four edits before writing any file. Preserve unknown and commented options."""
    old = validate(settings)
    address = str(ipaddress.IPv4Address(settings["address"]))
    pg = settings["db_backend"] == "POSTGRESQL"
    dsn = ("postgresql://{dbip}:{pg_port}/{db_service}" if pg else "//{dbip}/{db_service}").format(**settings)
    replacements = {"DSN": ("DBSERVICE", dsn),
                    "databaseUID": ("DBUSERNAME", settings["db_username"]),
                    "databasePWD": ("DBPASSWORD", settings["db_password"]),
                    "databaseProtocol": ("OCI", "POSTGRESQL" if pg else "OCI"),
                    "clusterName": ("CLUSTERNAME", settings["cluster_name"])}
    nic = settings.get("interface") or interface(address)
    original = {name: (CONFIG / name).read_bytes() for name in FILES}
    pristine = b"databaseUID=DBUSERNAME" in original["default.cfg"]
    # A partially edited config must not leave LoginServer and dbProcess
    # connected to different databases or falling back to compiled defaults.
    required = {(section, key) for section in ("dbProcess", "LoginServer")
                for key in ("DSN", "databaseUID", "databasePWD")}
    if pg:
        required.add(("dbProcess", "databaseProtocol"))
    result = {}
    for name, raw in original.items():
        lines = []
        section = ""
        for line in raw.decode("utf-8", errors="surrogateescape").splitlines(True):
            header = re.match(r"^\s*\[([^]]+)\]", line)
            if header:
                section = header.group(1)
            key, sep, value = line.rstrip("\r\n").partition("=")
            end = line[len(key + sep + value):]
            if sep and key in replacements:
                required.discard((section, key))
                token, wanted = replacements[key]
                # The old default.cfg had a literal Oracle address. Only
                # accept that placeholder in an otherwise unrendered template.
                literal = pristine and key == "DSN" and value == "//127.0.0.1/swg"
                if value != wanted and not literal and not (value == token and (pristine or key != "databaseProtocol")):
                    raise ValueError("{} in {} differs from the selected installation. Reconcile local.properties first.".format(key, name))
                line = key + "=" + wanted + end
            elif key in ("node0", "loginServerAddress", "centralServerAddress"):
                if value in ("HOSTIP", old.get("last_address")):
                    line = key + "=" + address + end
            elif key in ("chatServiceBindInterface", "customerServiceBindInterface") and nic:
                if (value == "eth0" and not Path("/sys/class/net/eth0").exists()) or settings.get("interface"):
                    line = key + "=" + nic + end
            elif key == "environmentVariable" and sep:
                line = key + sep + java_environment(value, settings["java_home"], old.get("last_java_home")) + end
            lines.append(line)
        result[name] = "".join(lines).encode("utf-8", errors="surrogateescape")
    if required:
        missing = ", ".join("[{}] {}".format(*item) for item in sorted(required))
        raise ValueError("Missing database settings in exe/linux. Check the installed configs for " + missing)
    return {CONFIG / name: data for name, data in result.items() if original[name] != data}


def publish(files):
    for path, content in files.items():
        write_file(path, content)
