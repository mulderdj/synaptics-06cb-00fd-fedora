#!/bin/bash
# Offline, rootless build. Does not touch the host system or the sensor.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
mkdir -p RPMS
podman run --rm --network=none --security-opt label=disable \
  -v "$PWD/SOURCES:/src/SOURCES:ro" -v "$PWD/SPECS:/src/SPECS:ro" -v "$PWD/RPMS:/out" \
  synatudor-build:f45 bash -euo pipefail -c '
    rb() { rpmbuild -bb --define "_topdir /tmp/rb" --define "_sourcedir /src/SOURCES" "$1"; }
    rb /src/SPECS/synatudor-libfprint.spec
    rpm -i --nosignature --nodeps /tmp/rb/RPMS/x86_64/synatudor-libfprint-*.rpm
    rb /src/SPECS/synatudor.spec
    find /tmp/rb/RPMS -name "*.rpm" -exec cp {} /out/ \;'
