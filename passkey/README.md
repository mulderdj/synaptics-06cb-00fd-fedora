# Passkeys approved by fingerprint (experimental)

Packages [linux-id](https://github.com/matejsmycka/linux-id) 0.2.6, which gives
browsers a virtual FIDO2 security key. The TPM protects the passkeys, and a
fingerprint match approves each use. It works with any reader fprintd supports.

## What is different here

linux-id normally runs as your own user, which gives every program you run access to
the TPM. Such a program could use your passkeys without a fingerprint. This package
runs linux-id as a separate system user instead:

- Only that user gets access to `/dev/uhid` and, through the `tss` group, the TPM.
- A polkit rule lets it check fingerprints, but not enroll or delete them.
- A small patch adds `--fprint-user`, so it checks your fingers and not its own.

PAM, SELinux policy and disk encryption are not changed. linux-id creates only
temporary TPM keys and stores nothing in the TPM.

## Read this first

- **Keep another way to sign in.** These passkeys cannot be backed up. Clearing the
  TPM, replacing the motherboard or losing the laptop loses them. Some firmware
  updates can clear the TPM.
- **Touch the reader only when you just started a sign-in.** The reader cannot show
  which site is asking.
- With several passkeys for one site, linux-id may only offer the first.
- Older sites that only support U2F need a dialog that this service cannot show.

## Build

Needs `podman` and `git`. Nothing here needs root. From the repository root:

    podman build -t synatudor-build:f45 container
    podman build -t linux-id-build:f45 passkey/container
    ./passkey/fetch-sources.sh
    ./passkey/build.sh          # offline, runs linux-id's own tests

## Install

Enroll a finger first with `fprintd-enroll`.

    sudo dnf install ./passkey/RPMS/linux-id-0*.rpm
    sudo udevadm control --reload
    sudo udevadm trigger --name-match=/dev/uhid
    sudo systemctl enable --now linux-id@$USER.service

Try it on https://webauthn.io, and choose the security key option if asked. Then
check that a finger you did not enroll is refused.

## Status

Tested on one laptop with Chromium: registering and signing in on webauthn.io, and
registering a passkey on claude.ai. On a software TPM, keys survive a restart, are
refused for other sites, and stop working after a TPM clear.

Not tested yet: refusing a wrong finger through this service, use after a reboot or
sleep, and Firefox.

## Undo

Delete these passkeys from your accounts first. Then:

    sudo systemctl disable --now linux-id@$USER.service
    sudo dnf remove linux-id
    sudo udevadm control --reload
    sudo udevadm trigger --name-match=/dev/uhid

`/var/lib/linux-id` stays behind. It holds site names, user names and TPM-encrypted
keys. The `linux-id` system user also stays.

## License

linux-id is MIT licensed, and so are the files in this directory. The licence text
is in linux-id's source and in the built package.
