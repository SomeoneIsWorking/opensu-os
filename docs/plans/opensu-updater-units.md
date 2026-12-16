---
id: 20
title: openSU's updater checks and stages the image through two root units the seat user may start
status: in-progress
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
  tested in the image with a stub `bootc`. Still to show on the Ally: polkit lets the seat user
  start both units without a password, and a check and a staging against the real origin.
