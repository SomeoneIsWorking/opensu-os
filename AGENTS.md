# Agents in this repo

- The product is the bootable image `localhost/painted-wall-os:latest`, defined by `Containerfile`;
  `system_files/` is copied over `/` in it. There is no `run.sh`: an image is not launched, it is
  built (`uv run --frozen python -m tools.image build`) and switched to on a machine
  (`tools.image send <host>`, then the printed `bootc switch`, which needs the user's sudo).
- `vendor/xone` is the player's xone fork, pinned by revision.
- `docs/project-goals.md`, `docs/project-state.md` and `docs/codemap.md` are the records.
