---
id: 5
title: The Ally's power limits (TDP Control) are missing in the image
status: resolved
created: 2026-12-15
updated: 2026-12-25
---

# The Ally's power limits (TDP Control) are missing in the image

Found 2026-12-15 (Fedora) while checking the Ally's kept Bazzite home in the image, after the
player said on 2026-12-15 that the image has more problems than the start menu's icon. Expected
(G001): the Ally keeps its power limits as on Bazzite.

The Ally's system tray holds OGC's TDP Control applet (`org.opengamingcollective.tdpcontrol`,
set to a TDP limit and a 2700 MHz GPU clock). It talks to `steamos-manager`, which on Bazzite sits
on PowerStation; InputPlumber runs beside them for the pad. The image ships none of the three, so
in a Plasma session with the Ally's config the tray drops the applet without a word and nothing
sets the power limits. Fedora's `tuned-ppd` (power profiles) is all the image has.

Fixed without any of the three. The kernel's ASUS armoury driver, which the image's kernel carries, has the
limits, and openSU sets them through its own root helper: Settings › Power has the profiles, each with its
share of the limit, and openSU lowers it while the machine is hot. Seen on the Ally with the image on 2026-12-25:
openSU's log says "balanced is held to 16 W for its heat" and lets go again, at every profile change it makes.
The tray's applet from Bazzite stays gone; openSU's page takes its place.
