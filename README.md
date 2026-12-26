# Synaptics 06cb:00fd fingerprint reader on Fedora 45 (experimental)

RPM packaging that runs [synaTudor](https://github.com/Popax21/synaTudor) for the
`06cb:00fd` reader next to Fedora's own fingerprint packages, without replacing them.

Tested on **one laptop**: a ThinkPad E15 Gen 3 with Fedora 45, glibc 2.44,
fprintd 1.94.5 and SELinux enforcing. Expect rough edges, and read
[docs/UNDO.md](docs/UNDO.md) before installing.

## Read this first

- synaTudor runs **Lenovo's proprietary Windows driver** in a sandboxed process.
  That driver is not in this repository. `fetch-sources.sh` downloads it from Lenovo.
- **Do not share the built `synatudor` RPM.** It contains Lenovo's files.
- The installer's SHA-256 matches the one other synaTudor ports use. I found no
  hash published by Lenovo to compare it with.
- If your PAM setup already has `with-fingerprint`, enrolled fingers will approve
  `sudo` and logins as soon as you enroll. These packages do not change PAM.
- The reader may store pairing state on its own chip. Removing the packages does
  not reset that.
- There are no automatic updates. A Fedora update to fprintd or glibc can break it.

## How it works

| Package | Contents |
|---|---|
| `synatudor-libfprint` | libfprint 1.95.2+tod1, private to `/usr/lib64/synatudor` |
| `synatudor` | the driver host, its launcher and the libfprint module |
| `synatudor-selinux` | a small policy module, see `SOURCES/synatudor.te` |
| `synatudor-activate` | one systemd drop-in that points fprintd at the private libfprint |

The SELinux module lets fprintd and the system bus use datagram sockets that belong
to `unconfined_service_t`. That covers any service running in that domain, not only
this launcher.

## Build

You need `podman`, `git` and `curl`. Nothing here needs root.

    lsusb -d 06cb:00fd          # check that you have this reader
    ./fetch-sources.sh
    podman build -t synatudor-build:f45 container
    ./build.sh                  # offline, writes to RPMS/

## Install

    cd RPMS
    sudo dnf install ./synatudor-libfprint-1*.rpm ./synatudor-1*.rpm ./synatudor-selinux-*.rpm
    sudo dnf install ./synatudor-activate-*.rpm      # this switches fprintd over
    sudo systemctl daemon-reload
    sudo systemctl stop fprintd.service

    fprintd-enroll -f right-index-finger
    fprintd-verify -f right-index-finger

Also try a finger you did not enroll. It must be rejected.

When upgrading, stop `fprintd.service` first and then `tudor-host-launcher.service`,
as two commands. Stopping both at once causes a 25 second wait.

## Status

Working: enroll, verify, rejecting other fingers, `sudo`, scanning again after a
cancelled scan, and sleep (longest tested: 4 min 20 s).

Known problems:

- After a bad read, a second touch can be needed.
- Once after waking, the reader was reported as already claimed and no
  lock-screen scan was logged. The password and the next scan worked.
- Overnight sleep has not been tested.

## Passkeys

With the reader working, [passkey/](passkey/README.md) adds passkeys in the browser
that are approved by fingerprint. It is a separate, optional package.

## Patches and credits

The base is [Manasi-ish/synaTudor](https://github.com/Manasi-ish/synaTudor) at
`27393384`, which adds `06cb:00fd` support to Popax21's synaTudor.

| Patch | Origin |
|---|---|
| 0001, 0002 | [n-ypy/synatudor-06cb-00fd-arch](https://github.com/n-ypy/synatudor-06cb-00fd-arch): shutdown fixes, restart a dead host |
| 0003 | [PR #80](https://github.com/Popax21/synaTudor/pull/80): seccomp and verify re-arm |
| 0004 | this repository: Fedora paths, local verified installer, sandbox memory limit |
| 0005 | [PR #67](https://github.com/Popax21/synaTudor/pull/67): timed waits (one commit) |
| 0006 | [PR #75](https://github.com/Popax21/synaTudor/pull/75): abort pending USB reads after a cancelled scan |

[Manasi-ish/synaptics-06cb-00fd-linux](https://github.com/Manasi-ish/synaptics-06cb-00fd-linux)
(Ubuntu) was also a reference. The packaging was made with help from Claude Code.

## License

LGPL-2.1, like synaTudor; see `LICENSE`. Files in `passkey/` are MIT licensed, like linux-id. This does not cover Lenovo's driver.
Not affiliated with Lenovo, Synaptics or Fedora.
