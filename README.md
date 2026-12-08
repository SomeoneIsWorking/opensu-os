# Painted Wall OS

An immutable Fedora KDE (Kinoite) image for handhelds and living-room PCs where
[Painted Wall](https://github.com/SomeoneIsWorking/painted-wall) is the one place games are added,
launched and played. The image holds only what needs root or the kernel; Painted Wall itself installs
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
