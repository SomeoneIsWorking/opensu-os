---
id: 5
title: The Ally's power limits (TDP Control) are missing in the image
status: open
created: 2026-12-15
updated: 2026-12-15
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

Proper fix, not yet built: ship PowerStation, `steamos-manager` and the applet (or G003's own power
app) in the image. It needs a decision on the Ally's input stack first: InputPlumber takes over the
pad that `hid_asus_ally` now drives natively.
