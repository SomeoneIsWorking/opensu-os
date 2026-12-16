# openSU OS

An immutable Fedora KDE (Kinoite) image for handhelds and living-room PCs where
[openSU](https://github.com/SomeoneIsWorking/opensu) is the one place games are added,
launched and played. The image holds only what needs root or the kernel; openSU itself installs
and updates in the user's home on its own schedule.

Built with AI assistance (Claude and other LLMs).

## Build and try

```sh
git submodule update --init
uv run --frozen python -m tools.image build
uv run --frozen python -m tools.image send <ssh-host>
```

`send` prints the command to run on the machine (`sudo bootc switch --transport oci-archive ...`);
the system it replaces stays as a boot entry to roll back to.

## Licences

This repository's code is MIT (`LICENSE`). The image also carries work from other projects:

- The Ally's speaker impulse response `game.wav`, from Bazzite, Apache-2.0
  (`system_files/usr/share/opensu-os/ally-speakers/`).
- Three wallpapers, fetched at build time from pinned revisions (`look/wallpapers.json`), each
  with its credit in its package's `COPYRIGHT` under `/usr/share/wallpapers/`:
  - Saturnian Profile, the default: Courtesy NASA/JPL-Caltech/Space Science Institute, edited by
    Julius Enriquez, from Budgie's backgrounds
    ([BuddiesOfBudgie/budgie-backgrounds](https://github.com/BuddiesOfBudgie/budgie-backgrounds)).
    The NASA image is public domain; the edit ships in that CC0 1.0 repository with its author's
    statement that it is public domain.
  - Neptune Purple Dark by fizzyizzy05
    ([fizzyizzy05/neptune-wallpapers-kde](https://github.com/fizzyizzy05/neptune-wallpapers-kde)),
    CC0 1.0 since that repository's first commit.
  - Leafy (Moon) by fvrests for Rosé Pine ([rose-pine/wallpapers](https://github.com/rose-pine/wallpapers)),
    CC0 1.0. That repository's licence was added in 2025, after the image was published there.
