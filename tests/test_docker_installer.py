"""Test Docker startup, the PostgreSQL wrapper and Compose settings without a Docker daemon."""
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
import unittest


DOCKER = Path(__file__).resolve().parents[1] / "docker"


@unittest.skipUnless(shutil.which("openssl"), "the Docker wrapper requires openssl")
class DockerInstaller(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        project = self.root / "docker"
        project.mkdir()
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.wrapper = project / "postgresql.sh"
        self.credentials = project / ".env.postgresql"
        self.log = self.root / "operations"
        for name in ("postgresql.sh", ".env.postgresql.example"):
            shutil.copy2(str(DOCKER / name), str(project))
        for repo in ("src", "dsrc", "stationapi", "serverdata"):
            (self.root / repo / ".git").mkdir(parents=True)
        database = self.root / "src/game/server/database/postgresql"
        database.mkdir(parents=True)
        (database / "manage.sh").touch()
        # Require the same Compose file and credentials on every invocation.
        # Fail if a different project's exported settings leaked into Compose.
        self.stub("docker", r'''
set -eu
[[ ! -v COMPOSE_PROJECT_NAME && ! -v SWG_PG_PASSWORD && ! -v SWG_PG_ADMIN_PASSWORD ]]
if [[ $1 == inspect ]]; then echo "$STOP_CODE"; exit; fi
[[ "$*" == "compose --env-file .env.postgresql -f docker-compose.postgresql.yml "* ]]
shift 5
echo "$*" >> "$LOG"
case "$1" in
    ps) echo "$RUNNING" ;;
    build) exit "$BUILD_CODE" ;;
    run) if [[ ${!#} == restore-chat ]]; then cat > "$LOG.chat"; fi ;;
esac
''')
        self.stub("git", 'echo "git $*" >> "$LOG"\n')
        self.env = dict(os.environ, PATH=str(self.bin) + ":" + os.environ["PATH"],
                        LOG=str(self.log), RUNNING="", STOP_CODE="0", BUILD_CODE="0",
                        COMPOSE_PROJECT_NAME="another-project", SWG_PG_PASSWORD="old", SWG_PG_ADMIN_PASSWORD="other")

    def stub(self, program, text):
        path = self.bin / program
        path.write_text("#!/bin/bash\n" + text)
        path.chmod(0o700)

    def call(self, *args, success=True):
        self.log.write_text("")
        result = subprocess.run([str(self.wrapper)] + list(args), env=self.env, cwd=str(self.root),
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(result.returncode == 0, success, result.stdout.decode())
        return self.log.read_text().splitlines()

    def test_distinct_private_passwords_and_explicit_first_run(self):
        oracle = self.credentials.with_name(".env")
        oracle.write_text("keep\n")
        self.assertEqual(self.call("update", success=False), [])
        self.assertFalse(self.credentials.exists())
        self.assertEqual(self.call("prepare"), ["ps --status running -q swg", "build --pull swg", "up -d --wait postgres"])
        saved = self.credentials.read_bytes()
        values = {line.partition("=")[2] for line in saved.decode().splitlines() if "_PASSWORD=" in line}
        self.assertEqual(len(values), 2)
        for value in values:
            self.assertRegex(value, r"^[0-9a-f]{64}$")
        self.assertEqual(stat.S_IMODE(self.credentials.stat().st_mode), 0o600)
        (self.root / "dsrc/.git").rmdir()
        actions = self.call("install")
        self.assertEqual(actions[1], "git -C .. submodule update --init --recursive -- dsrc")
        self.assertEqual(actions[-2:], ["run --rm --no-deps -T swg bash /entrypoint.sh initialize", "up -d swg"])
        self.assertEqual(saved, self.credentials.read_bytes())
        self.assertEqual(oracle.read_text(), "keep\n")

    def test_account_credentials_are_private_and_do_not_enable_integration(self):
        self.assertEqual(self.call("accounts-init"), [])
        path = self.credentials.with_name(".env.postgresql.accounts")
        original = path.read_bytes()
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
        secrets = [line.split("=", 1)[1] for line in original.decode().splitlines()
                   if line.split("=", 1)[0].endswith(("_KEY", "_PASSWORD", "_SECRET"))]
        self.assertEqual(len(set(secrets)), 15)
        self.assertTrue(all(len(key) == 64 for key in secrets))
        self.call("accounts-init", success=False)
        self.assertEqual(path.read_bytes(), original)
        self.assertEqual(self.call("config", "--services"), ["config --services"])
        self.credentials.write_text("SWG_ACCOUNTS_ENABLED=true\n")
        self.stub("docker", 'echo "$*" >> "$LOG"\n')
        self.assertEqual(self.call("config", "-q"), [
            "compose --env-file .env.postgresql --env-file .env.postgresql.accounts -f docker-compose.accounts.yml config -q"])
        path.unlink()
        self.assertEqual(self.call("up", success=False), [])
        self.credentials.write_text("SWG_ACCOUNTS_ENABLED=typo\n")
        self.assertEqual(self.call("up", success=False), [])

    def test_quic_requires_both_switches_and_a_station(self):
        self.call("accounts-init")
        self.assertEqual(self.call("quic-init", success=False), [])
        self.credentials.write_text("SWG_ACCOUNTS_ENABLED=false\nSWG_QUIC_ENABLED=true\n")
        self.assertEqual(self.call("up", success=False), [])
        self.credentials.write_text("SWG_ACCOUNTS_ENABLED=true\n")
        self.call("quic-init")
        credentials = self.credentials.with_name(".env.postgresql.quic")
        self.assertEqual(stat.S_IMODE(credentials.stat().st_mode), 0o600)
        values = dict(line.split("=", 1) for line in credentials.read_text().splitlines())
        for role in ("LOGIN", "WORLD"):
            self.assertRegex(values[f"SWG_QUIC_{role}_KEY"], r"^[A-F0-9]{64}$")
        self.assertNotEqual(values["SWG_QUIC_LOGIN_KEY"], values["SWG_QUIC_WORLD_KEY"])
        self.assertEqual(self.call("quic-init", success=False), [])
        self.credentials.write_text("SWG_ACCOUNTS_ENABLED=true\nSWG_QUIC_ENABLED=true\n")
        self.assertEqual(self.call("up", success=False), [])
        negative = credentials.read_text().replace("STATION=", "STATION=4294967296")
        credentials.write_text(negative)
        self.assertEqual(self.call("up", success=False), [])
        credentials.write_text(negative.replace("4294967296", "123"))
        self.stub("docker", 'echo "$*" >> "$LOG"\n')
        self.assertIn("-f docker-compose.quic.yml config -q", self.call("config", "-q")[0])

    def test_build_before_stop_and_no_update_after_unsaved_shutdown(self):
        self.call("prepare")
        self.env.update(RUNNING="game", BUILD_CODE="1")
        self.assertEqual(self.call("update", success=False), ["build --pull swg"])
        self.env.update(BUILD_CODE="0", STOP_CODE="1")
        stopped = ["build --pull swg", "ps --status running -q swg", "stop swg"]
        self.assertEqual(self.call("update", success=False), stopped)
        self.env["STOP_CODE"] = "0"
        self.assertEqual(self.call("update"), stopped + [
            "up -d --wait postgres", "run --rm --no-deps -T swg bash /entrypoint.sh update", "up -d swg"])

    def test_restore_reads_relative_path_only_with_game_stopped(self):
        self.call("prepare")
        self.env["RUNNING"] = "game"
        backup = self.root / "saved chat.db"
        backup.write_bytes(b"snapshot\0")
        for args in [("install",), ("prepare",), ("restore-chat", backup.name)]:
            self.assertEqual(self.call(*args, success=False), ["ps --status running -q swg"])
        self.env["RUNNING"] = ""
        self.assertEqual(self.call("restore-chat", "missing", success=False), ["ps --status running -q swg"])
        self.assertEqual(self.call("restore-chat", backup.name)[-1],
                         "run --rm --no-deps -T swg bash /entrypoint.sh restore-chat")
        self.assertEqual(self.log.with_suffix(".chat").read_bytes(), backup.read_bytes())


@unittest.skipUnless(shutil.which("docker"), "requires the Docker Compose CLI")
class PostgresqlCompose(unittest.TestCase):
    def test_optional_account_topology(self):
        accounts = DOCKER.parents[1] / "swg-accounts"
        if not (accounts / "compose.galaxy.yaml").is_file():
            self.skipTest("requires the optional sibling swg-accounts checkout")
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "settings"
            keys = "DB_PASSWORD API_PASSWORD GAME_KEY IMPORT_KEY DISCOVERY_KEY AUDIT_WRITE_KEY AUDIT_READ_KEY AUDIT_DB_PASSWORD AUDIT_API_PASSWORD IDENTITY_DB_PASSWORD IDENTITY_ADMIN_PASSWORD OIDC_CLIENT_SECRET OWNERSHIP_KEY DISCIPLINE_KEY ENTITLEMENT_KEY"
            config.write_text("SWG_PG_ADMIN_PASSWORD=test-admin\nSWG_PG_PASSWORD=test-game\n"
                              "SWG_PUBLIC_IP=127.0.0.1\nSWG_ACCOUNT_GALAXY=example\n"
                              "SWG_STATION_SCHEME=gcc32\nIDENTITY_ADMIN=operator\n" +
                              "".join(key + "=test-" + key + "\n" for key in keys.split()))
            env = {k: v for k, v in os.environ.items() if k in
                   ("PATH", "HOME", "USERPROFILE", "SYSTEMROOT", "DOCKER_CONFIG", "APPDATA", "PROGRAMFILES", "PROGRAMDATA", "LOCALAPPDATA", "TEMP", "TMP")}
            def model(file):
                return json.loads(subprocess.check_output(
                    ["docker", "compose", "--env-file", str(config), "-f", file, "config", "--format", "json"],
                    cwd=DOCKER, env=env))["services"]
            standalone = model("docker-compose.postgresql.yml")
            self.assertEqual(set(standalone), {"postgres", "swg"})
            self.assertNotIn("SWG_ACCOUNT_GAME_KEY", standalone["swg"]["environment"])
            managed = model("docker-compose.accounts.yml")
            self.assertEqual(set(managed), {"postgres", "swg", "accounts-db", "accounts-api",
                                            "migrate", "audit-api", "audit-db", "admin", "keycloak", "keycloak-db"})
            self.assertEqual(managed["swg"]["environment"]["SWG_ACCOUNT_GAME_KEY"], "test-GAME_KEY")
            api = managed["accounts-api"]["environment"]
            self.assertEqual(api["Provisioning__Schemes__example"], "gcc32")
            self.assertEqual(api["Provisioning__AllowPassthrough"], "false")
            self.assertFalse(api["RosterSources__kuat"])
            for service in ("accounts-db", "audit-db", "keycloak-db", "postgres"):
                self.assertFalse(managed[service].get("ports"))
            for service in ("accounts-api", "audit-api", "admin"):
                self.assertTrue(all(port["host_ip"] == "127.0.0.1" for port in managed[service]["ports"]))

            self.assertNotIn("certificates", managed)
            with config.open("a") as f:
                f.write("SWG_QUIC_STATION=123\nSWG_QUIC_LOGIN_KEY=test-login\nSWG_QUIC_WORLD_KEY=test-world\n")
            secure = model("docker-compose.quic.yml")
            server = secure["swg"]
            self.assertEqual(server["build"]["args"]["SWG_QUIC"], "true")
            self.assertEqual({(p["host_ip"], str(p["published"]), p["protocol"]) for p in server["ports"]},
                             {("127.0.0.1", "44453", "udp"), ("127.0.0.1", "44463", "udp")})
            self.assertEqual(secure["certificates"]["network_mode"], "none")
            self.assertEqual(secure["accounts-api"]["environment"]["Provisioning__AllowPassthrough"], "false")
            for name, service in secure.items():
                for mount in service.get("volumes", []):
                    if mount["source"] == "authorities":
                        self.assertEqual(name, "certificates")
                    if mount["source"] in {"api-tls", "game-tls"} and name != "certificates":
                        self.assertTrue(mount["read_only"])
                        self.assertEqual(name, {"api-tls": "accounts-api", "game-tls": "swg"}[mount["source"]])

    def test_postgresql_project(self):
        if subprocess.call(["docker", "compose", "version"], stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL):
            self.skipTest("requires Docker Compose v2")
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            for name in ("postgresql.sh", "docker-compose.postgresql.yml", "postgresql-init.sql"):
                shutil.copy2(str(DOCKER / name), str(project))
            settings = project / ".env.postgresql"
            settings.write_text("SWG_PG_ADMIN_PASSWORD=test-admin\nSWG_PG_PASSWORD=test-game\n"
                                "SWG_PUBLIC_IP=127.0.0.1\n")
            env = {k: v for k, v in os.environ.items() if not k.startswith(("SWG_", "COMPOSE_", "TUMBLEWEED_"))}
            env.update(COMPOSE_PROJECT_NAME="another-project", SWG_PG_ADMIN_PASSWORD="old", SWG_PG_PASSWORD="other")
            wrapper = str(project / "postgresql.sh")
            default = json.loads(subprocess.check_output([wrapper, "config", "--format", "json"], env=env))
            with settings.open("a") as private:
                private.write("COMPOSE_PROJECT_NAME=swg-test\nTUMBLEWEED_SNAPSHOT=20261223\n")
            custom = json.loads(subprocess.check_output(
                [wrapper, "--profile", "migration", "config", "--format", "json"], env=env))
        self.assertEqual(default["name"], "swg-postgresql")
        self.assertEqual(set(default["services"]), {"postgres", "swg"})
        self.assertEqual(default["services"]["swg"]["build"]["args"]["TUMBLEWEED_SNAPSHOT"], "latest")
        self.assertEqual(default["services"]["swg"]["environment"]["SWG_PG_MAJOR"], "19")
        postgres = default["services"]["postgres"]
        self.assertEqual(postgres["image"], "postgres:19-bookworm")
        self.assertIn("install -o postgres", postgres["entrypoint"][-1])
        self.assertIn("/run/swg-init.sql", [v["target"] for v in postgres["volumes"]])
        self.assertIn("psql -XwqAt -h postgres", postgres["healthcheck"]["test"][-1])
        self.assertNotIn("test-game", postgres["healthcheck"]["test"][-1])
        self.assertEqual(postgres["environment"]["POSTGRES_PASSWORD"], "test-admin")
        self.assertEqual(postgres["environment"]["SWG_PG_PASSWORD"], "test-game")
        self.assertEqual([v["target"] for v in postgres["volumes"] if v["type"] == "volume"],
                         ["/var/lib/postgresql"])

        self.assertEqual(custom["name"], "swg-test")
        services = custom["services"]
        self.assertEqual(set(services), {"postgres", "swg", "migrate"})
        self.assertEqual(services["migrate"]["build"]["target"], "importer")
        for service in ("swg", "migrate"):
            self.assertEqual(services[service]["build"]["args"]["TUMBLEWEED_SNAPSHOT"], "20261223")
            self.assertEqual(services[service]["environment"]["PGPASSWORD"], "test-game")


class OracleEntrypoint(unittest.TestCase):
    def test_address_update_uses_separate_sqlplus_lines_and_reports_failures(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "exe/linux").mkdir(parents=True)
            (root / "exe/linux/localOptions.cfg").write_text("[ConnectionServer]\n")
            # Capture the SQL and simulate an Oracle failure before any server starts.
            stubs = r"""
hostname() { echo 192.0.2.10; }
ant() { :; }
sqlplus() {
    local input
    input=$(cat)
    if [[ $input == *"update cluster_list"* ]]; then
        printf '%s\n' "$input" > address.sql
        echo "Oracle update failed"
        return 1
    fi
    echo 1
}
"""
            entry = (DOCKER / "entrypoint.sh").read_text().replace("cd /swg-main", "cd .")
            env = dict(os.environ, SWG_DATABASE="ORACLE", SWG_REQUIRE_CHAT="0", SWG_PUBLIC_IP="192.0.2.20")
            run = subprocess.run(["bash", "-c", stubs + entry], cwd=temp, env=env, timeout=10,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            sql = (root / "address.sql").read_text().splitlines()
            self.assertIn("update cluster_list set address='192.0.2.10' where name='swg';", sql)
            self.assertEqual(sql[-1], "exit success commit")
            self.assertIn("whenever sqlerror exit failure rollback", sql)
            self.assertNotEqual(run.returncode, 0)
            self.assertIn(b"Oracle update failed", run.stdout)
