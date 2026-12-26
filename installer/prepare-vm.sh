#!/bin/bash
# Run once when building a new VM. Never called by ant swg or update_swg.
set -euo pipefail
cd "$(dirname "$0")"
[[ $EUID == 0 ]] || { echo "Run this image provisioning script as root." >&2; exit 1; }
case "${1:-}" in
    '') mode=systemd ;;
    --prepared-container) mode=container ;;
    *) echo "Usage: $0 [--prepared-container]" >&2; exit 2 ;;
esac
pg=/usr/lib/postgresql19/bin
data=/var/lib/pgsql/swg19
if [[ -e /etc/swg/vm.properties || -e "$data" || -e /var/lib/pgsql/data/PG_VERSION ||
      -e /home/swg/build.xml || -L /home/swg/build.xml || -e /home/swg/swg-main ||
      -L /home/swg/swg-main || -L /home/swg || -e /usr/lib/oracle || -e /run/postgresql/.s.PGSQL.5432 ]]; then
    echo "Existing installation detected. Use a new image and keep the old server intact." >&2
    exit 1
fi
if id swg >/dev/null 2>&1; then
    [[ $(id -u swg) != 0 && $(getent passwd swg | cut -d: -f6) == /home/swg &&
       -d /home/swg && $(stat -c %U /home/swg) == swg ]] ||
        { echo "Use an unprivileged swg account with its own /home/swg directory." >&2; exit 1; }
fi
if [[ $mode == systemd ]]; then
    bash tumbleweed-packages.sh vm
fi
id swg >/dev/null 2>&1 || useradd -m -s /bin/bash swg
install -d -m 0755 -o postgres -g postgres /run/postgresql
runuser -u postgres -- "$pg/initdb" -D "$data" -E UTF8 --locale=C --auth-local=peer --auth-host=scram-sha-256
cat >>"$data/postgresql.conf" <<'CONF'
listen_addresses = ''
unix_socket_directories = '/run/postgresql'
CONF
if [[ $mode == systemd ]]; then
    install -m 0644 swg-postgresql.service /etc/systemd/system/
    systemctl daemon-reload
    systemctl enable --now swg-postgresql.service
else
    runuser -u postgres -- "$pg/pg_ctl" -D "$data" -l "$data/server.log" -w start
fi
for attempt in {1..60}; do
    if runuser -u postgres -- "$pg/pg_isready" -qh /run/postgresql; then break; fi
    if (( attempt == 60 )); then
        echo "PostgreSQL 19 did not accept local connections. Check the server log before continuing." >&2
        exit 1
    fi
    sleep 1
done
runuser -u postgres -- "$pg/createuser" -h /run/postgresql --no-createdb --no-createrole --no-superuser swg
runuser -u postgres -- "$pg/createdb" -h /run/postgresql -O swg swg
runuser -u swg -- "$pg/psql" -Xw -h /run/postgresql -d swg -c 'select current_user, version()'

install -d /etc/swg
install -m 0644 postgresql.properties /etc/swg/vm.properties
cat >>/etc/swg/vm.properties <<'ANT'
# Follow the JDK running Ant across distribution upgrades.
java_home.64=${java.home}
ANT
cat >/etc/profile.d/swg.sh <<'ENV'
export PATH="/usr/lib/postgresql19/bin:$PATH"
export PGHOST=/run/postgresql
ENV
# Follow the image builder's checkout. An exported release uses master.
branch=${SWG_INSTALL_BRANCH:-$(git -C .. symbolic-ref -q --short HEAD 2>/dev/null || echo master)}
git check-ref-format --branch "$branch" >/dev/null
printf '%s\n' "$branch" >/etc/swg/branch
install -D -m 0755 launch-vm.sh /usr/local/bin/swg-install
install -m 0644 -o swg -g "$(id -gn swg)" vm-build.xml /home/swg/build.xml
install -D -m 0644 swg-install.desktop /usr/share/applications/swg-install.desktop
echo "PostgreSQL 19 is ready. Log in as swg and run ant swg or choose Install SWG Server."
