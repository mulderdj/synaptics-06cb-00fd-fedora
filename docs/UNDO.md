# Undo

Fedora's own `libfprint` and `fprintd` packages are never replaced or edited.
`synatudor-activate` contains one systemd drop-in, and that drop-in is the only
thing that points fprintd at the experimental library.

If you installed the passkey service, undo that first: see
[passkey/README.md](../passkey/README.md#undo).

## Step 1: return to Fedora's libfprint (always do this first)

    sudo dnf remove synatudor-activate
    sudo systemctl daemon-reload
    sudo systemctl stop fprintd.service
    sudo systemctl stop tudor-host-launcher.service

Stop them in that order. Stopping both at once causes a 25 second wait.

Check (neither command needs root):

    systemctl cat fprintd.service      # must not mention synatudor
    rpm -V libfprint fprintd           # must print nothing

The reader now goes back to being unsupported, and logins use the password.
You can stop here: the remaining packages are inactive.

## Step 2: remove the rest

    sudo dnf remove synatudor synatudor-libfprint synatudor-selinux
    sudo semodule -l | grep synatudor  # must print nothing

Review dnf's list before confirming. It must not include libfprint or fprintd.

## Step 3 (optional): remove the data

- `/var/lib/tudor`: meant for pairing data. In testing it stayed empty after enrolling
  and sleeping. If it ever has files, keep a root-only backup before deleting.
- `/var/lib/fprint/<user>/syna_tudor_relink`: enrolled fingerprints.
  Best deleted before step 1, while the driver still works: `fprintd-delete $USER`

List both directories before deleting anything in them.

## If sudo or login hangs waiting for the reader

1. Press Ctrl+C or wait for the timeout. The password prompt comes next.
2. If that fails, reboot, press `e` in the GRUB menu and add
   `systemd.mask=fprintd.service` to the end of the `linux` line.
   This lasts for one boot and changes nothing on /boot. Then do step 1.

## What cannot be undone

The sensor can store pairing state on its own chip. No pairing data was saved on
the Linux side, so it is unknown whether the chip was changed. Removing the
packages does not reset it. Another OS may need to pair with the sensor again.
