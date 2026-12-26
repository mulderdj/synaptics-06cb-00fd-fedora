#!/bin/bash
# Offline, rootless build of linux-id. Does not touch the host, the TPM or the reader.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"; mkdir -p RPMS
podman run --rm --network=none --security-opt label=disable \
  -v "$PWD/SOURCES:/src/SOURCES:ro" -v "$PWD/SPECS:/src/SPECS:ro" -v "$PWD/RPMS:/out" \
  linux-id-build:f45 bash -euo pipefail -c '
    rpmbuild -bb --define "_topdir /tmp/rb" --define "_sourcedir /src/SOURCES" /src/SPECS/linux-id.spec
    cp /tmp/rb/RPMS/x86_64/*.rpm /out/'
