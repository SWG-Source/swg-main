"""Run the foreground shell entry points with a private stand-in TaskManager."""
import os
from pathlib import Path
import shutil
import signal
import subprocess
import tempfile
import time
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ForegroundLauncher(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for folder in ("installer", ".swg", "build/bin"):
            (self.root / folder).mkdir(parents=True)
        for name in ("exec.sh", "startServer.sh", "startWithLogging.sh", "installer/config.py",
                     "installer/server.py", "installer/console.py", "installer/install_profile.py"):
            shutil.copy2(str(ROOT / name), str(self.root / name))
        shutil.copy2(shutil.which("sleep"), str(self.root / "build/bin/TaskManager"))
        (self.root / ".swg/login.log").write_text("old session\n")
        self.env = dict(os.environ, PATH=str(self.root) + ":" + os.environ["PATH"])
        ant = self.root / "ant"
        ant.write_text(r'''#!/bin/bash
set -eu
echo "$*" >> commands
if [[ $1 == stop ]]; then
    echo "final save" >> .swg/world.log
    kill "$(cat manager.pid)"
    exit
fi
[[ $* == "-Dstart_timeout=0 start" ]]
if [[ -f refused ]]; then exit 7; fi
echo "chat online" >> .swg/chat.log
echo "login online" >> .swg/login.log
echo "world online" >> .swg/world.log
./build/bin/TaskManager 20 >/dev/null 2>&1 </dev/null &
echo $! > manager.pid
''')
        ant.chmod(0o700)

    def test_logging_console_waits_and_requests_one_saved_stop(self):
        process = subprocess.Popen(["bash", str(self.root / "startWithLogging.sh")],
                                   env=self.env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        try:
            log = self.root / "output.log"
            for _ in range(150):
                if process.poll() is not None or (log.exists() and "world online" in log.read_text()):
                    break
                time.sleep(0.05)
            self.assertIsNone(process.poll())
            self.assertIn("world online", log.read_text())
            process.send_signal(signal.SIGTERM)
            output = process.communicate(timeout=12)[0].decode()
            self.assertEqual(process.returncode, 0, output)
            self.assertNotIn("old session", output)
            self.assertIn("chat online\nlogin online\nworld online\nfinal save\n", output)
            self.assertEqual(output, log.read_text())
            self.assertEqual((self.root / "commands").read_text().splitlines(),
                             ["-Dstart_timeout=0 start", "stop"])
        finally:
            if process.poll() is None:
                process.kill()
                process.communicate()

    def test_refused_start_preserves_failure_and_never_stops_another_instance(self):
        (self.root / "refused").touch()
        result = subprocess.run(["bash", str(self.root / "exec.sh")], env=self.env, timeout=12)
        self.assertEqual(result.returncode, 7)
        self.assertEqual((self.root / "commands").read_text(), "-Dstart_timeout=0 start\n")
