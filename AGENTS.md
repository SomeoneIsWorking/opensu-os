# Agents in this repo

- The product is the bootable image `localhost/opensu-os:latest`, defined by `Containerfile`;
  `system_files/` is copied over `/` in it. There is no `run.sh`: an image is not launched, it is
  built (`uv run --frozen python -m tools.image build`) and switched to on a machine
  (`tools.image send <host>`, then the printed `bootc switch`, which needs the user's sudo).
- `vendor/xone` is the player's xone fork, pinned by revision.
- `docs/project-goals.md`, `docs/project-state.md` and `docs/codemap.md` are the records.
- The Ally (`ssh ally`) is the family's and stays on: agents never power it off, cold-boot it or
  use `rtcwake` on it (its RTC alarm did not wake it from power-off, so a cold boot needs the
  user's hand). It reboots into a restaged image only when the coordinator says so.
