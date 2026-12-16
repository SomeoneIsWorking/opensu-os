---
id: 24
title: A greeter ended from outside stays in plasmalogin's seat and stops the next relogin
status: resolved
created: 2026-12-16
updated: 2026-12-16
---

# A greeter ended from outside stops the next relogin

Found 2026-12-16 on the Ally (image `df662836`) through openSU issue 334: openSU's Switch to Gaming
Mode ended Plasma at 21:45:32 and plasmalogin started nothing, though `Relogin=true` (drop-in
`50-opensu-os-relogin.conf`) and `Session=opensu` (`zz-opensu-session.conf`) were both in place.
The seat stayed black until plasmalogin was restarted at 21:46:55, which signed in to openSU.

Cause (plasma-login-manager 6.8.4, `src/daemon`): at 20:47:39 a keyboard proof (plan 12) opened the
greeter with the seat's `SwitchToGreeter`, which adds a second `Display` to the seat, and at
20:47:56 ended it with `loginctl terminate-session c1`. `Greeter::onHelperFinished` emits `failed`
only for a session or tty error, so a greeter killed from outside never stops its `Display`; it
stays in `Seat::m_displays`. When the autologin session ended, `Seat::displayStopped` found that
display still listed, so it only switched to its dead VT and never ran `setupAutoLogin` and
`start()` for a new display. The relogin setting and openSU's selector were right; the earlier
switches that day (10:56 to 19:17) relogged in each time.

Fix: the procedure. A greeter opened for a proof is left by restarting `plasmalogin` while the Ally
is idle (that restart signs in again through autologin), never by ending the greeter's session;
`AGENTS.md` says so. plasmalogin keeping a dead greeter's display is an upstream defect
(`Display` should stop when its greeter's helper ends without a login); not reported upstream yet.

Shown 2026-12-16 on the Ally after a reboot into image `ec62f229`: Switch to desktop from openSU
signed in to Plasma (22:12) and Switch to Gaming Mode from the desktop signed in to openSU (22:13),
each through the relogin, and the round trip again at 22:20 (openSU issue 334).
