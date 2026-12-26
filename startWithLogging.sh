#!/bin/bash
set -eu
cd "$(dirname "$0")"
umask 077
# Leave the launcher in the foreground so a supervisor can request a saved stop.
exec > >(trap '' TERM HUP; exec tee -i output.log) 2>&1
exec bash ./startServer.sh
