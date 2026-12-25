"""Database operations used by Ant. The caller selects one driver for the entire run."""
import os
from pathlib import Path
import re
import subprocess

from config import pg_host, write_file

DB = Path("src/game/server/database")
PG = DB / "postgresql"
IDS = DB / "tools/station_id_scheme"
TEMPLATES = Path("build/templates.sql")


def pg_environment(s):
    env = os.environ.copy()
    # For socket installs, use the same directory with system libpq and
    # psycopg's bundled libpq, which may have different compile-time defaults.
    env.update(PGHOST=pg_host(s), PGDATABASE=s["db_service"], PGPORT=s["pg_port"],
               PGUSER=s["db_username"], SWG_CLUSTER=s["cluster_name"], SWG_ADDRESS=s["address"],
               SWG_PG_MAJOR=s["pg_major"], SWG_ACCOUNT_LIMIT=s["max_characters_per_account"],
               SWG_CLUSTER_LIMIT=s["max_characters_per_cluster"], SWG_SLOTS=s["character_slots"])
    env.setdefault("PGCONNECT_TIMEOUT", "10")
    if s["db_password"] != "@libpq":
        env["PGPASSWORD"] = s["db_password"]
    return env


def psql(s, *args):
    return subprocess.check_output(["psql", "-XwqAt", "-v", "ON_ERROR_STOP=1"] + list(args),
                                   env=pg_environment(s))


def manage(s, action):
    subprocess.check_call(["bash", str(PG / "manage.sh"), action, str(TEMPLATES)], env=pg_environment(s))


def oracle(s, sql):
    # Keep passwords out of the process list and logs.
    if '"' in s["db_password"]:
        raise ValueError("SQL*Plus cannot use this quoted password")
    session = ("whenever oserror exit failure rollback\nwhenever sqlerror exit failure rollback\n"
               "set define off echo off feedback off heading off pagesize 0 linesize 32767 trimout on\n"
               'connect {db_username}/"{db_password}"@//{dbip}/{db_service}\n').format(**s)
    result = subprocess.run(["sqlplus", "-s", "-L", "/nolog"],
                            input=(session + sql + "\nexit success commit\n").encode(),
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    error = re.search(rb"(?m)^(?:ORA|SP2|TNS)-[0-9]+", result.stdout)
    if result.returncode or error:
        code = error.group().decode() if error else "exit {}".format(result.returncode)
        raise ValueError("Oracle operation failed ({}). Check the connection, schema and update logs.".format(code))
    return result.stdout.strip()


def oracle_script(s, operation):
    directory = DB / "build/linux"
    command = ["perl", "database_update.pl", "--username=" + s["db_username"],
               "--service={dbip}/{db_service}".format(**s),
               "--loginusername=" + s["db_username"], "--goldusername=" + s["db_username"]]
    command.extend({"create": ["--create", "--packages"], "update": ["--delta"], "drop": ["--drop"]}[operation])
    subprocess.check_call(command, cwd=str(directory), env=dict(os.environ, DB_PASSWORD=s["db_password"]))


def preflight(s, allow_empty=False):
    """Return true only when the selected database is empty and initialization was requested."""
    if s["db_backend"] == "POSTGRESQL":
        manage(s, "preflight" if allow_empty else "check")
        values = psql(s, "-c", "select current_setting('server_version_num')::int / 10000,"
                              " to_regclass('public.version_number') is null").decode().strip()
        s["pg_major"], empty = values.split("|")
        return empty == "t"
    if oracle(s, "select count(*) from user_objects;") == b"0":
        if not allow_empty:
            raise ValueError("Expected an existing Oracle world. Check the configured service and user.")
        return True
    version = int(oracle(s, "select version_number from version_number;"))
    if version > 272 or version < 1:
        raise ValueError("Unsupported Oracle schema version {}".format(version))
    if int(oracle(s, "select count(*) from cluster_list where name='{cluster_name}';".format(**s))) != 1:
        raise ValueError("The configured cluster does not exist on this Oracle server")
    return False


def refresh_oracle_checker(s, command):
    # The original update_swg can load the new label target via antcall
    # before compiling the new source. Its old binary lacks "verify".
    def obsolete():
        usage = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        return usage.returncode == 2 and usage.stderr.startswith(b"usage: stationIdScheme classify ")

    if not obsolete():
        return
    cache = Path("build/CMakeCache.txt")
    home = "CMAKE_HOME_DIRECTORY:INTERNAL=" + str(Path("src").resolve())
    if not cache.is_file() or home not in cache.read_text(errors="replace").splitlines():
        raise ValueError("Outdated account checker. Run ant update_swg from the updated checkout.")
    print("Updating the legacy account checker before checking station IDs.", flush=True)
    subprocess.check_call(["cmake", "--build", "build", "--target", "stationIdScheme"],
                          env=dict(os.environ, JAVA_HOME=s["java_home"], ORACLE_HOME=s["oracle_home"]))
    if obsolete():
        raise ValueError("Account checker is still outdated. Check the source revision and rerun ant update_swg.")


def station_ids(s, label=False, before_upgrade=False):
    pg = s["db_backend"] == "POSTGRESQL"
    args = ["build/bin/stationIdScheme"]
    if pg:
        rows = psql(s, "-f", str(IDS / "export_pg.sql"))
        args.append("--postgresql")
    else:
        if label or before_upgrade:
            refresh_oracle_checker(s, args)
        rows = oracle(s, "@" + str(IDS / "export.sql"))
    labelled = any(row.startswith(b"label\t") for row in rows.splitlines())

    def run(*command):
        result = subprocess.run(args + list(command), input=rows, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        write_file(Path(".swg/station-ids-{}.log".format(command[0])), result.stderr)
        return result

    if labelled or pg:
        status = run("verify").returncode
        if status == 2:
            raise ValueError("Account checker does not support verification. Run ant update_swg with the matching source.")
        if status:
            raise ValueError("Invalid or contradictory station ID scheme. See .swg/station-ids-verify.log")
        return
    if not label and not before_upgrade:
        raise ValueError("This Oracle world has no station ID label. Run ant update_database before starting.")
    result = run("classify")
    if result.returncode and s["station_id_scheme"] in ("gcc32", "gcc64"):
        result = run("assert", s["station_id_scheme"])
    if result.returncode:
        raise ValueError("Account evidence is incomplete or mixed. See .swg/station-ids-classify.log. "
                         "Only if known, set station_id_scheme = gcc32 or gcc64 in local.properties.")
    if label:
        oracle(s, result.stdout.decode())
        print("Recorded the original station ID scheme.")


def oracle_cluster(s):
    oracle(s, """insert into cluster_list (id, name, num_characters, address, secret, locked, not_recommended)
             select (select nvl(max(id)+1,1) from cluster_list), '{cluster_name}', 0, '{address}', 'N', 'N', 'N'
             from dual where not exists (select 1 from cluster_list where name='{cluster_name}');""".format(**s))


def oracle_limits(s):
    limits = [int(s[k]) for k in ("max_characters_per_account", "max_characters_per_cluster", "character_slots")]
    oracle(s, """update default_char_limits set account_limit={}, cluster_limit={};
                 update default_character_slots set num_slots={} where character_type_id=1;""".format(*limits))


def upgrade_oracle(s, fresh):
    if fresh:
        oracle_script(s, "create")
        oracle_cluster(s)
        oracle_limits(s)
    else:
        if not Path("build/bin/stationIdScheme").is_file():
            raise ValueError("Run ant compile_src before updating so account IDs can be checked first")
        station_ids(s, before_upgrade=True)
    oracle_script(s, "update")
    if int(oracle(s, "select version_number from version_number;")) != 272:
        raise ValueError("Oracle update did not reach schema 272")
    bad = oracle(s, "select count(*) from user_objects where object_type in ('PACKAGE', 'PACKAGE BODY') and status='INVALID';")
    if bad != b"0":
        raise ValueError("Oracle has invalid packages. Review USER_ERRORS before restarting.")
    if Path("build/bin/stationIdScheme").exists():
        station_ids(s, label=True)
    elif oracle(s, "select count(*) from station_id_scheme;") != b"1":
        raise ValueError("Run ant compile_src and ant label_station_id_scheme before starting")


def deploy(s, fresh):
    if s["db_backend"] == "POSTGRESQL":
        if not fresh:
            station_ids(s)
        manage(s, "initialize" if fresh else "update")
    else:
        upgrade_oracle(s, fresh)
        load_templates(s)


def load_templates(s):
    if s["db_backend"] == "POSTGRESQL":
        manage(s, "refresh")
    else:
        if not TEMPLATES.read_bytes().endswith(b"exit success commit\n"):
            raise ValueError("Incomplete Oracle template file. Regenerate it with ant process_templates.")
        oracle(s, "@" + str(TEMPLATES))


def action(s, name):
    pg = s["db_backend"] == "POSTGRESQL"
    if name == "load_templates":
        load_templates(s)
    elif name == "postgres_boot":
        if not pg:
            raise ValueError("Select db_backend = POSTGRESQL before booting PostgreSQL")
        preflight(s)
        station_ids(s)
        manage(s, "boot")
    elif name == "label_station_id_scheme":
        station_ids(s, label=True)
    elif name == "create_database":
        if not preflight(s, allow_empty=True):
            raise ValueError("Database already initialized. Use ant update_database.")
        if pg:
            manage(s, "install")
        else:
            upgrade_oracle(s, True)
    elif name == "update_database":
        preflight(s)
        if pg:
            station_ids(s)
            manage(s, "upgrade")
        else:
            upgrade_oracle(s, False)
    elif name == "add_new_cluster":
        manage(s, "cluster") if pg else oracle_cluster(s)
    elif name == "configure_limits":
        manage(s, "limits") if pg else oracle_limits(s)
    elif name == "drop_database" and not pg:
        oracle_script(s, "drop")
    else:
        raise ValueError("Unsupported database operation " + name)
