# Agents in this repo

- The product is the bootable image `localhost/opensu-os:latest`, defined by `Containerfile`;
  `system_files/` is copied over `/` in it. There is no `run.sh`: an image is not launched, it is
  built (`uv run --frozen python -m tools.image build`) and switched to on a machine
  (`tools.image send <host>`, which stages it from `~/opensu-os.ociarchive`, the machine's one bootc
  origin, with passwordless sudo, and otherwise prints the command for the user's sudo).
- `vendor/xone` is the player's xone fork, pinned by revision.
- `docs/project-goals.md`, `docs/project-state.md` and `docs/codemap.md` are the records.
- The Ally (`ssh ally`) is the family's and stays on: agents never power it off, cold-boot it or
  use `rtcwake` on it; a cold boot needs the user's hand. A normal reboot into a staged image needs
  no go while the Ally is idle: openSU's `GET http://127.0.0.1:7311/state` shows no `inGame`,
  `launching`, `remotePlay` or remote guests.
