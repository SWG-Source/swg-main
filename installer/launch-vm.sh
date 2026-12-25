#!/bin/bash
# Desktop and terminal shortcut for the new VM. Always run as the game user.
set -euo pipefail
if [[ $(id -un) != swg || ! -r /etc/swg/vm.properties ]]; then
    echo "Log in as swg on the prepared PostgreSQL VM." >&2
    exit 1
fi
source /etc/profile.d/swg.sh
case "${1:-install}" in
    install) target=swg ;;
    migrate) target=prepare_migration ;;
    checkout) target=checkout ;;
    *) echo "Usage: swg-install [install|migrate|checkout]" >&2; exit 2 ;;
esac
cd "$HOME"
if [[ ! -e swg-main ]]; then
    git clone --branch "$(cat /etc/swg/branch)" https://github.com/SWG-Source/swg-main.git swg-main
fi
cd swg-main
if [[ ! -f installer/build.py ]]; then
    echo "Existing checkout lacks the new installer. Check its branch before continuing." >&2
    exit 1
fi
[[ $target == checkout ]] && exit 0
ant "$target"
if [[ $target == swg ]]; then
    echo "Installed. Run 'cd ~/swg-main && ant start' to start the server."
else
    echo "Prepared a migration destination. Follow docs/postgresql/INSTALL.md before copying data."
fi
