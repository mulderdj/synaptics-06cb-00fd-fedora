#!/bin/bash
# Fetches linux-id at a pinned commit and vendors its Go dependencies, which Go
# checks against go.sum. Needs the linux-id-build:f45 image.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")/SOURCES"
out=linux-id-0.2.6-vendored.tar.gz; commit=4290c0adf833e259acf289a28c1dc7a9c65f72ec
[ -e "$out" ] && { echo "have $out"; exit; }
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
git init -q "$tmp/git"
git -C "$tmp/git" fetch -q --depth 1 https://github.com/matejsmycka/linux-id "$commit"
mkdir "$tmp/src"
git -C "$tmp/git" archive --prefix=linux-id-0.2.6/ "$commit" | tar x -C "$tmp/src"
podman run --rm --security-opt label=disable -v "$tmp/src:/v" linux-id-build:f45 \
  bash -euc 'cd /v/linux-id-0.2.6; go mod verify; go mod vendor'
tar czf "$tmp/out" -C "$tmp/src" linux-id-0.2.6
mv "$tmp/out" "$out"; echo "fetched $out"
