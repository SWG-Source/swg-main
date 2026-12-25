#!/bin/bash
# Image builder only. Run on a clean Leap 16.1 x86_64 image.
set -euo pipefail
source /etc/os-release
[[ $ID == opensuse-leap && $VERSION_ID == 16.1 && $(uname -m) == x86_64 && $EUID == 0 ]] ||
    { echo "Run as root on a fresh openSUSE Leap 16.1 x86_64 image." >&2; exit 1; }
case "${1:-vm}" in
    vm) pg=(postgresql19-server) ;;
    client) pg=() ;;
    *) echo "Expected vm or client" >&2; exit 2 ;;
esac

# The distribution repo currently provides 18. Use the versioned PostgreSQL
# packages from the openSUSE database project, including its matching libpq.
repo() {
    if ! zypper --no-refresh lr "$1" >/dev/null 2>&1; then
        zypper --non-interactive ar -f "$2" "$1"
    fi
}
repo swg-leap https://download.opensuse.org/distribution/leap/16.1/repo/oss/
repo swg-pg https://download.opensuse.org/repositories/server:/database:/postgresql/16.1/
zypper --non-interactive --gpg-auto-import-keys refresh swg-leap swg-pg
install_packages=(zypper --non-interactive --no-refresh install --no-recommends)
"${install_packages[@]}" --from swg-pg postgresql19 libpq5 "${pg[@]}"
"${install_packages[@]}" git-core ca-certificates-mozilla gcc13-c++ make cmake ant \
    java-17-openjdk-devel flex bison perl libboost_headers-devel libboost_program_options-devel \
    libcurl4 libxml2-devel ncurses-devel pcre-devel sqlite3 sqlite3-devel python313 \
    python313-pip openssh-clients iproute2 hostname psmisc procps rsync which tar unzip patch \
    diffutils gzip shadow cpio

# Some cloud images ship a Kerberos runtime newer than the development
# repository. Both -devel packages pull in krb5-devel through curl. In that
# specific case use only the matching signed client headers and link to the
# installed shared libraries. Never downgrade a runtime or ignore RPM deps.
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
if LC_ALL=C "${install_packages[@]}" --dry-run --from swg-pg postgresql19-devel >"$tmp/plan" 2>&1; then
    "${install_packages[@]}" --from swg-pg postgresql19-devel
    "${install_packages[@]}" libcurl-devel
elif grep -q 'krb5-devel' "$tmp/plan"; then
    echo "Kerberos header versions differ. Staging signed client headers under /opt/swg."
    (
        cd "$tmp"
        headers() {
            local repo=$1 package=$2 runtime=$3 folder=$4
            local version
            version=$(rpm -q --qf '%{VERSION}-%{RELEASE}' "$runtime")
            zypper --non-interactive --pkg-cache-dir "$tmp" --no-refresh download --from "$repo" "$package=$version"
            local file="$repo/x86_64/$package-$version.x86_64.rpm"
            rpmkeys --checksig "$file"
            rpm2cpio "$file" | cpio -id --quiet "./usr/include/$folder/*"
        }
        headers swg-leap libcurl-devel libcurl4 curl
        headers swg-pg postgresql19-devel libpq5 pgsql
        test -s usr/include/curl/curl.h && test -s usr/include/pgsql/libpq-fe.h || exit 1
        install -d /opt/swg/include /opt/swg/lib
        cp -R usr/include/{curl,pgsql} /opt/swg/include/
        ln -sfn /usr/lib64/libcurl.so.4 /opt/swg/lib/libcurl.so
        ln -sfn /usr/lib64/libpq.so.5 /opt/swg/lib/libpq.so
    )
else
    cat "$tmp/plan" >&2
    exit 1
fi
# Miff invokes cpp by name. Do not change the system compiler alternatives.
install -d /opt/swg/bin
for tool in gcc g++ cpp; do
    ln -sfn "$(command -v "$tool-13")" "/opt/swg/bin/$tool"
done
/usr/lib/postgresql19/bin/psql --version | grep -E ' 19\.'
