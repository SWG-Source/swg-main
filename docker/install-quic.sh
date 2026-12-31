#!/bin/bash
# Pinned Linux x86-64 runtime and matching headers. Called only by the QUIC build.
set -euo pipefail
[[ $(uname -m) == x86_64 ]]
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
package() {
    curl -fsSL --proto '=https' --proto-redir '=https' --retry 3 --max-time 120 "$1" -o "$2"
    echo "$3  $2" | sha256sum -c -
}
package https://api.nuget.org/v3-flatcontainer/microsoft.native.quic.msquic.openssl/2.6.5/microsoft.native.quic.msquic.openssl.2.6.5.nupkg client.zip 60B524E059BD6BE05838171866F3DA9F8B16746FBB4D07688836EE113415C20A
package https://packages.microsoft.com/debian/13/prod/pool/main/libm/libmsquic/libmsquic_2.6.5_amd64.deb linux.deb 9F11C1EC49C1B34A562FF7987A10BC35968FF3462B7D3E1BBCEEC654B2335F02
package https://deb.debian.org/debian/pool/main/n/numactl/libnuma1_2.0.19-1_amd64.deb numa.deb E578583F73F8208564E5035B18AA729C441FC7ECB389C666923552E123F4D655
headers=https://raw.githubusercontent.com/microsoft/msquic/v2.6.5/src/inc
package "$headers/msquic_posix.h" msquic_posix.h A0E11C5EB1A4BBD5E18E4F7A381DD024064DF2EE76ED555B49C0B8A66C15F526
package "$headers/quic_sal_stub.h" quic_sal_stub.h 8849135A95FEE2A49373E168C12A89380DE46E23C2136E6B0597394D09A9614C
unzip -p client.zip build/native/include/msquic.h >msquic.h
for deb in linux.deb numa.deb; do ar p "$deb" data.tar.xz | tar xJ; done
dest=/opt/swg/quic
install -d "$dest"
install -m 644 msquic.h msquic_posix.h quic_sal_stub.h "$dest/"
install -m 755 usr/lib/x86_64-linux-gnu/libmsquic.so.2.6.5 "$dest/libmsquic.so.2"
install -m 755 usr/lib/x86_64-linux-gnu/libnuma.so.1.0.0 "$dest/libnuma.so.1"
echo "$dest" >/etc/ld.so.conf.d/swg-quic.conf
ldconfig
