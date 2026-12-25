"""Keep the original shell launchers in the foreground, with live output."""
from contextlib import ExitStack
from pathlib import Path
import signal
import subprocess
import sys
import time

import server


def run():
    logs = [Path(".swg") / (name + ".log") for name in ("chat", "login", "world")]
    offsets = [path.stat().st_size if path.exists() else 0 for path in logs]
    stop_requested = False

    def request_stop(signum, frame):
        nonlocal stop_requested
        stop_requested = True

    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, request_stop)

    # Finish startup before handling an interrupt. A failed or duplicate start
    # must never shut down the installation already running in another terminal.
    status = subprocess.call(["ant", "-Dstart_timeout=0", "start"], start_new_session=True)
    if status:
        return status
    manager = next((pid for pid, name in server.processes().items() if name == "TaskManager"), None)
    if manager is None:
        sys.exit("TaskManager exited during startup. Check the logs in .swg.")

    with ExitStack() as files:
        streams = []
        for path, offset in zip(logs, offsets):
            stream = files.enter_context(path.open("rb"))
            stream.seek(offset)
            streams.append(stream)
        while True:
            running = server.processes().get(manager) == "TaskManager"
            for stream in streams:
                for chunk in iter(lambda: stream.read(65536), b""):
                    sys.stdout.buffer.write(chunk)
            sys.stdout.buffer.flush()
            if not running:
                return status
            if stop_requested:
                status = subprocess.call(["ant", "stop"], start_new_session=True)
                if status:
                    return status
                stop_requested = False
            time.sleep(0.5)


if __name__ == "__main__":
    sys.exit(run())
