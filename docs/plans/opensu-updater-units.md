---
id: 20
title: openSU's updater checks and stages the image through two root units the seat user may start
status: done
created: 2026-12-16
---

# openSU's updater checks and stages the image through two root units

openSU's OS tab (openSU plan 111) shows the running image, checks for an update and stages it, and
then asks the player to restart. It does this as the seat's user, without a password. Requested
2026-12-16 through the coordinator.

## Design

- `/usr/libexec/opensu-os/update check|apply` runs `bootc upgrade --check` or `bootc upgrade`
  (staging only, no reboot). A check and a staging never run at once (`flock`). Before and after
  the run it writes `/run/opensu-os/update.json` (0644, replaced by rename):
  `{"state": "checking"|"applying"|"idle"|"failed", "error": null|"<last lines of bootc's output>",
  "at": "<UTC time>", "status": <bootc status --format=json>}`. An update the check found is
  `status.status.booted.cachedUpdate`, and a staged one is `status.status.staged`.
- `opensu-os-update-check.service` and `opensu-os-update.service` are root oneshots running it. A
  polkit rule (`/usr/share/polkit-1/rules.d/50-opensu-os-update.rules`) lets the active local seat
  user start exactly these two units; it grants nothing else.
- Sudoers was not used: it would give the user root `bootc` command lines. With the units, the user
  can only trigger two fixed actions, and status is readable without root.

## What openSU runs

- Check: `systemctl start opensu-os-update-check.service`, which returns once the check ends (exit
  status 0 on success), then read `/run/opensu-os/update.json`.
- Stage: `systemctl start --no-block opensu-os-update.service`, then poll the file until `state`
  leaves `applying`; `idle` with a non-null `status.status.staged` means restart to finish.
- Status without acting: read the file; when it is missing (nothing has run since boot), start the
  check.

## Progress

- The script, the units and the rule are in the image. The script's states and error path were
  tested in the image with a stub `bootc`.
- On the Ally (2026-12-16 10:08, image `3e9cdc64`), as the seat user under the user manager, where
  openSU runs: `systemctl start --no-ask-password` started both units without a password, each
  exited 0, and `update.json` read `idle` with the booted digest; with nothing newer in the
  archive, `cachedUpdate` and `staged` stayed null. The same call from an ssh session, and a restart
  of another unit, were refused. The check peaked at 7.9 GB of memory reading the 4 GB OCI archive.
- With the oci-archive origin, the check's cgroup peaked at 7.9 GB, then 4 GB on a second run:
  26 MB anonymous and about 4 GB of page cache. containers/image's oci-archive transport unpacks
  the whole archive into `/var/tmp` (3.9 GB there) before bootc reads it. `tools.image send` now
  keeps an OCI layout directory, `~/opensu-os.oci`, as the origin, which bootc reads in place. On the
  Ally (2026-12-16 10:18, the same image `3e9cdc64` under the new origin) the check peaked at
  75.5 MB in 0.39 s, with nothing written to `/var/tmp`.
- A real update through openSU's System tab (2026-12-16): `tools.image send --layout-only` wrote
  image `edb7fbae` (openSU f6d7f83a) into `~/opensu-os.oci` while the Ally booted `3e9cdc64`. Update
  started the check at 10:45:42, which ended 0.39 s later with `cachedUpdate` `edb7fbae`, then the
  staging at 10:46:02, which ended at 10:46:50 (1.5 GB peak, while importing the changed layers)
  with `staged` `edb7fbae`. After a reboot at 10:48 the Ally booted `edb7fbae` from the same origin,
  with no failed units, the pad service serving 3 calibrated pads, and the keyboard drawn on
  activation.
