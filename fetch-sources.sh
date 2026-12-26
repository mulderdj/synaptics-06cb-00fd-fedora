#!/bin/bash
# Downloads the sources that are not in this repository into SOURCES/.
# Git sources are pinned by commit, Lenovo's installer by SHA-256.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")/SOURCES"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

git_source() { # url commit prefix output
  [ -e "$4" ] && { echo "have $4"; return; }
  git init -q "$tmp/$3"
  git -C "$tmp/$3" fetch -q --depth 1 "$1" "$2"
  git -C "$tmp/$3" archive --format=tar --prefix="$3/" "$2" | gzip -n > "$tmp/out"
  mv "$tmp/out" "$4"; echo "fetched $4"
}
git_source https://github.com/Manasi-ish/synaTudor \
  273933843a79290c99dc58bf95e8fd2986dbe01a synaTudor synaTudor-27393384.tar.gz
git_source https://gitlab.freedesktop.org/3v1n0/libfprint.git \
  461d57c64cabea5320438388a16aa4b41a9a90cc libfprint-tod libfprint-1.95.2+tod1.tar.gz

exe=xalc0l0fqu9mwjc0.exe
sha=d1f3d87dfbee744fa8cdd1d7085724899a2f72a25eaff897d772b3e13cd518d0
if [ ! -e "$exe" ]; then
  curl -fL --proto '=https' -o "$tmp/$exe" "https://download.lenovo.com/consumer/mobiles/$exe"
  echo "$sha  $tmp/$exe" | sha256sum -c -
  mv "$tmp/$exe" "$exe"
fi
echo "$sha  $exe" | sha256sum -c -
