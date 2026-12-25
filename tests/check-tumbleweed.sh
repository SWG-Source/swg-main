#!/bin/bash
# Build and verify a candidate without connecting to an operator's world.
set -euo pipefail
cd "$(dirname "$0")/.."
tag=${TUMBLEWEED_SNAPSHOT:-latest}
snapshot=$tag
if [[ $tag == latest ]]; then
    # Check that the rolling build actually reached the published distribution,
    # including when Docker has cached a build of the same registry tag.
    snapshot=$(curl -fsSL --retry 2 https://download.opensuse.org/tumbleweed/repo/oss/media.1/media |
        sed -n 's/^openSUSE-\([0-9]\{8\}\)-x86_64-.*/\1/p')
fi
[[ $snapshot =~ ^[0-9]{8}$ ]] || { echo "Expected a published Tumbleweed snapshot (YYYYMMDD)." >&2; exit 1; }

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
docker build --pull --iidfile "$tmp/id" -f docker/Dockerfile.postgresql \
    --build-arg TUMBLEWEED_SNAPSHOT="$tag" --build-arg MAKE_JOBS="${MAKE_JOBS:-4}" .
image=$(cat "$tmp/id")
docker run --rm --network none --entrypoint bash "$image" -ec '
    set -o pipefail
    actual=$(cat /etc/swg/tumbleweed-snapshot)
    if [[ $actual != "$1" ]]; then
        echo "Built $actual, expected $1. Rebuild with TUMBLEWEED_SNAPSHOT=$1." >&2
        exit 1
    fi
    test -s /etc/swg/build-packages.txt
    cmake --build build --target regex_pattern_test
    build/bin/regex_pattern_test
    ldd build/bin/SwgGameServer | grep libpcre2-8
    python3 -B installer/build.py validate_outputs
    sqlite3 -readonly /config-templates/stationchat.db "pragma quick_check" | grep -x ok
    tail -n 1 build/templates.sql | grep -E "^\\\\set swg_expected_rows [1-9][0-9]*$"
' check "$snapshot"
printf 'Verified image %s for Tumbleweed %s\n' "$image" "$snapshot"
