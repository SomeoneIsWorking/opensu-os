# Goals

The player, 2026-11-24 (Ally, then on Bazzite): "I don't think I like Bazzite anymore, I'd much rather
either install Fedora KDE on this with openSU or just go nuts making my own openSU distro
(again Fedora KDE based but immutable)". 2026-12-06: "Yea immutable works". 2026-12-08 (Fedora
desktop): "I also wanna start the work on the distro and try it on Ally".

What it holds (the player, 2026-12-06): "I was thinking we can also bundle like my xone driver edit
(with soft pairing) to the distro and add the pairing starter option and also options to disconnect
controllers and such with the xone dongle in painted wall and the desktop mode should probably include
a small desktop app for power/rgb/system updates/xone driver things, you know, things that aren't part
of KDE and painted wall also needs its own updater as an app and distro updater as a distro".
"This is gonna be soo good imo, we don't need Lutris, Steam or anything else"; "People can still
install Steam if they want to I guess". "I also dunno how we'll handle app updates like Painted Wall
updates in the distro, I hope we don't have to update the whole distro everytime".

The player, 2026-12-09 (fedora session), on renaming this repo with openSU: "Sure, I don't think
we need display-name.txt, you can make it a const".

## Success

- G001: the Ally boots the image, signs in to openSU's session and plays its games as it does on
  Bazzite, with the built-in pad, power limits and the Xbox dongle.
- G006: the image ships its own tuned kernel in place of Fedora's stock one: the Ally's
  patches (`hid_asus_ally` for paddles, gyro and lights) and the performance patches that make
  CachyOS's kernels fast, so a Fedora base gives up nothing to CachyOS (promised to the player
  2026-12-06 when they chose Fedora over CachyOS; recorded 2026-12-11 after the first boot on the
  Ally lacked the pad driver).
- G002: the player's xone fork with soft pairing is in the image; openSU starts the dongle's
  pairing and disconnects its controllers.
- G003: a small desktop-mode app for power, lights, system updates and the xone driver.
- G004: openSU updates apart from the image (its own updater, a versioned folder with the
  previous one kept); the image updates with bootc only for system parts.
- G005: an installer ISO for fresh machines.

## Constraints

- Few pieces, each owned and proven (the user, 2026-12-16, Fedora): opensu-os must not turn into a
  bundle of many glued-together parts that imitates an experience where nothing works well, which is
  what the user left Bazzite over. Upstream components come first; every fork exists to send its
  change upstream and is pinned only until upstream has it; a workaround layer is a defect to remove,
  not a feature. Audit of the image against this: issue 23 (`image-glue-audit.md`).

## Not goals

- Shipping Lutris or other launchers in the image; the player may install them. Steam may ship
  (the user, 2026-12-19, Ally: not opposed), though fumarole is the user's preferred way to play
  Steam games.
- openSU inside the image.
