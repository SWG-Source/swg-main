"""Exercise the PostgreSQL 19 wrapper in a private checkout without a Docker daemon."""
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
        self.wrapper = project / "postgresql19.sh"
        self.credentials = project / ".env.postgresql19"
        self.log = self.root / "operations"
        for name in ("postgresql19.sh", ".env.postgresql.example"):
            shutil.copy2(str(DOCKER / name), str(project))
        for repo in ("src", "dsrc", "stationapi", "serverdata"):
            (self.root / repo / ".git").mkdir(parents=True)
        database = self.root / "src/game/server/database/postgresql"
        database.mkdir(parents=True)
        (database / "manage.sh").touch()
        # Require the project name, file and credentials on every invocation.
        # Fail if a different project's exported passwords leaked into Compose.
        self.stub("docker", r'''
set -eu
[[ ! -v SWG_PG_PASSWORD && ! -v SWG_PG_ADMIN_PASSWORD ]]
if [[ $1 == inspect ]]; then echo "$STOP_CODE"; exit; fi
[[ "$*" == "compose --env-file .env.postgresql19 -p swg-postgresql19 -f docker-compose.postgresql19.yml "* ]]
shift 7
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
                        SWG_PG_PASSWORD="old", SWG_PG_ADMIN_PASSWORD="other")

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
        old = self.credentials.with_name(".env.postgresql")
        old.write_text("keep\n")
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
        self.assertEqual(old.read_text(), "keep\n")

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
