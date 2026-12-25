#!/bin/bash
# Provision a fresh Tumbleweed image. Never run during game updates or startup.
set -euo pipefail
source /etc/os-release
[[ $ID == opensuse-tumbleweed && ${VERSION_ID:-} =~ ^[0-9]{8}$ && $(uname -m) == x86_64 && $EUID == 0 ]] ||
    { echo "Run as root on a fresh openSUSE Tumbleweed x86_64 image." >&2; exit 1; }

case "${1:-vm}" in
    vm)     extra=(postgresql19-server openssh-clients) ;;
    client) extra=() ;;
    *) echo "Expected vm or client" >&2; exit 2 ;;
esac

# Use one signed OSS repository for both runtime and development packages.
# Keep the normal VM repositories untouched for subsequent distribution updates.
snapshot=${2:-$VERSION_ID}
if [[ $snapshot == latest && ${1:-vm} == client ]]; then
    base=https://download.opensuse.org
elif [[ $snapshot == "$VERSION_ID" ]]; then
    base=https://download.opensuse.org/history/$snapshot
else
    echo "Requested snapshot $snapshot does not match Tumbleweed $VERSION_ID." >&2
    exit 1
fi
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cat >"$tmp/swg.repo" <<EOF
[swg-oss]
name=openSUSE Tumbleweed $snapshot
baseurl=$base/tumbleweed/repo/oss/
enabled=1
gpgcheck=1
EOF
zypp=(zypper --non-interactive --reposd-dir "$tmp" --cache-dir "$tmp/cache")
if ! "${zypp[@]}" refresh swg-oss; then
    echo "Cannot refresh Tumbleweed $snapshot. Check the network and use a recent published snapshot." >&2
    exit 1
fi
zypp+=(--no-refresh)
if [[ $snapshot == latest ]]; then
    # Only the disposable Docker base can be ahead of or behind the published
    # repository. Sync the whole base before installing development packages.
    "${zypp[@]}" dup --no-recommends
fi
"${zypp[@]}" install --no-recommends --repo swg-oss \
    postgresql19 postgresql19-devel "${extra[@]}" \
    git-core ca-certificates-mozilla gcc-c++ make cmake ant java-devel flex bison perl \
    libboost_headers-devel libboost_program_options-devel libcurl-devel libxml2-devel \
    ncurses-devel pcre2-devel sqlite3 sqlite3-devel python3 python3-pip \
    iproute2 hostname psmisc procps rsync which tar unzip patch diffutils gzip shadow

/usr/lib/postgresql19/bin/psql --version | grep -E ' 19\.'
jdk=$(java -XshowSettings:properties -version 2>&1 | sed -n 's/^ *java.home = //p')
[[ -x $jdk/bin/javac && -f $jdk/include/jni.h && -f $jdk/lib/server/libjvm.so ]] ||
    { echo "The default Java installation must be a JDK with JNI support." >&2; exit 1; }
if [[ ${1:-vm} == client ]]; then
    install -d /opt/swg
    ln -s "$jdk" /opt/swg/jdk
fi
install -d /etc/swg
rpm -q --qf '%{VERSION}\n' openSUSE-release | tee /etc/swg/tumbleweed-snapshot
rpm -qa --qf '%{NAME}-%{VERSION}-%{RELEASE}.%{ARCH}\n' | LC_ALL=C sort > /etc/swg/build-packages.txt
