---
id: 2
title: Bazzite's greenboot undid the rollback and booted the image again
status: resolved
created: 2026-12-11
updated: 2026-12-11
---

# Bazzite's greenboot undid the rollback and booted the image again

Observed 2026-12-11: after `rpm-ostree rollback` from the image and a reboot into Bazzite, the
Ally's next boot (21:07) came up on the image again. Expected: Bazzite stays the default.

Cause: `bootc switch` on Bazzite left `greenboot_next_deployment_id` (the image) in grubenv. On
the Bazzite boot greenboot-healthcheck saw the booted deployment differ from it, logged "GRUB
kernel fallback detected - new deployment failed to boot" and ran `bootc rollback`, which put the
image first again.

Fix on the Ally: roll back from the image and unset `greenboot_next_deployment_id` and
`fallback` in grubenv in the same root step. For the image: switching from a greenboot system
must leave grubenv consistent with what is booted; going back is `rpm-ostree rollback` plus that
unset, or `bootc switch` back to Bazzite's own image.

Done on the Ally 2026-12-11: rolled back with the grubenv entries unset, Bazzite booted and
greenboot passed without acting, and at the player's word the image's deployment was deleted
(`rpm-ostree cleanup -r`), leaving Bazzite the one boot entry. Root steps go through
`pkexec` from the KDE desktop session, whose polkit agent asks the player; Game Mode has no agent.
