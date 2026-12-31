# Agents in this repo

- openSU's agent (`~/repo/opensu`) owns this repository too (2026-12-22); it has no agent of its own.
- The product is the bootable image `localhost/opensu-os:latest`, defined by `Containerfile`;
  `system_files/` is copied over `/` in it. There is no `run.sh`: an image is not launched, it is
  built (`uv run --frozen python -m tools.image build`) and switched to on a machine
  (`tools.image send <host>`, which stages it from the OCI layout `~/opensu-os.oci`, the machine's one
  bootc origin, with passwordless sudo, and otherwise prints the command for the user's sudo).
- `vendor/xone` is the player's xone fork, pinned by revision.
- `docs/project-goals.md`, `docs/project-state.md` and `docs/codemap.md` are the records.
- The Ally (`ssh ally`) is the family's and stays on: agents never power it off, cold-boot it or
  use `rtcwake` on it; a cold boot needs the user's hand. A restart into a staged image goes
  only through re-harness `restart_host.py run ally`, which refuses one that may not come back, and only while
  openSU's `GET http://127.0.0.1:7311/state` shows no `inGame`, `launching`, `remotePlay` or remote guests.
- A change of how the machine starts reaches the Ally only after `tools.disk_vm proof` passes on an installed
  image and the user has said yes (`docs/start.md`).
- While an agent works on the Ally, `agents-keep-awake.service`, an enabled user unit in
  `~/.config/systemd/user` (a `systemd-inhibit --what=sleep` block, so the screen still dims),
  keeps it from sleeping across reboots. The agent enables it when its work on the Ally starts and
  disables and removes it when that work ends: the Ally must be able to sleep once agents are done.
  Never a transient `systemd-run` copy.
- A proof that opens plasmalogin's greeter with the seat's `SwitchToGreeter` leaves it by
  restarting `plasmalogin` while the Ally is idle, never with `loginctl terminate-session` on the
  greeter's session: plasmalogin keeps a greeter ended that way in its seat, and the next session
  end then gets no relogin and a black screen (issue 24).
- The repository is public since 2026-12-18 at the user's word, after a clean go-public audit; its
  libfprint fork (`vendor/libfprint`) is public with it so a recursive clone works. Run the
  go-public audit before a commit that could carry private data.
