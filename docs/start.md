# The start, and a machine whose start fails

Plan 37. What keeps a start from ending, what happens then, and how to get in.

## A slow processor

- `systemd-generators/opensu-os-slow-clock` times 5000 empty loops before any unit starts, in the initramfs and in the system. At
  80 ms or more (10 ms is normal) it lifts every time limit and watchdog through drop-ins in systemd's generator folder. The same
  file serves the user's own systemd.
- `systemd-nsresourced` takes seconds to load a BPF program, and every user lookup asks it once its socket exists. The socket waits
  for `/run/opensu-os/started`, so nothing in the start waits on it.
- `systemd-resolved`, `systemd-oomd` and `systemd-userdbd` give up after three tries in ten minutes: a unit with `Restart=always`
  that hangs would otherwise hold `sysinit.target` for ever.

## Marks

| Mark | Meaning |
| --- | --- |
| `/run/opensu-os/started` | `multi-user.target` is reached (`opensu-os-started.service`): the way in hands over to `sshd` |
| `/sysroot/opensu-os/starting` | Written in the initramfs, taken away by `start-good` once a session has drawn. Still there at the next start: the last one failed |
| `boot_counter`, `boot_success` in `grubenv` | GRUB counts down at each start that was not good; after the third it starts the older system |

`start-good`, in the older system after a fallback, makes that system the one that starts, writes the failed image's digest to
`/var/lib/opensu-os/failed-image` (which `update` then does not offer) and the failed start's errors to `failed-starts.txt`. At every
good start it writes today's people into the older system's `/etc`.

## The way in

`opensu-os-way-in.service` runs `way-in start` in the initramfs: it unpacks `/usr/lib/opensu-os/way-in.tar` (made by
`way-in/make-tree` from the image's own programs) into a tmpfs at `/run/opensu-os/way-in` and stays there under a changed root,
until the system takes over, where systemd starts it again within a second. (Carried over, it would keep the kernel's
SELinux label, which may neither run its programs nor open its sockets.) It reads nothing of the installed system but `/sysroot/opensu-os/way-in`, which `way-in-save` writes
at each good start: networks, ssh host keys, people and their keys, and the network devices' drivers and firmware (up to 40 MB), 0700 root. The
drivers come from the system's own folder where it still has them.

- It opens nothing where `sshd` is off or the firewall refuses ssh. Only keys count. Somebody who is root today without a password is
  root there; somebody who becomes root by their password does it with `su - NAME-root`; anybody else is not let in.
- NetworkManager takes the network through `way-in yield` before it starts. The way in takes it back when NetworkManager ends, or has had no
  route for 90 s in a start that is not over. After the start it keeps the network as long as NetworkManager does not run, or has none itself.
- Its `/dev`, `/run`, `/sys` and `/proc` are slaves of the system's: it sees what is mounted there later, and leaving takes nothing away.
- `systemctl` ignores what it is told under a changed root unless `SYSTEMD_IGNORE_CHROOT=1` is set, which everything in here has.
- Where the system's own `sshd` is switched off or refuses its settings, the way in stays after the start. A damaged `/etc` never
  changes what was saved; `sshd` switched off does, and closes the way in.
- `sshd.service` does not start while the way in answers. If it does not listen 60 s after the start is over, the way in opens again.
- Signed in: `why` (what failed), `log` (the journal of this start and those before), `system` (a shell in the machine's own system),
  `restart`.
- A journal that never reached the disk is copied to `/sysroot/opensu-os/journal/` every 20 s and joins the others at the next good start.

## On the screen

`start-screen/` draws a page of text, a QR code and choices on the console, for volume keys, pad and keyboard; `start-menu` writes its pages.
It asks what to start after a start that failed, or when a volume key is held, before the system is made ready; Repair stays there. A start
that is not over after three minutes (twenty at a crawling processor) shows why.

## The battery

UPower powers the machine off at 8 % (`UPower.conf.d/50-opensu-os.conf`). Asleep, `system-sleep/opensu-os-battery` sets the clock's
alarm for when the battery should be near 12 %, and powers off then or goes back to sleep.

## Checking it

- `uv run --frozen python -m unittest tests.test_start`
- `uv run --frozen python -m tools.disk_vm install`, then `proof [CASE …] [--cpu 15]`: breaks an installed system in a VM in each way and
  signs in. `patch` puts the working tree's files on that VM's disk, to try a change without a new image.
- `uv run --frozen python -m tools.vm make --probe tools/probes/start.sh`, then `boot --seconds 600 --cpu 15`: the start at a crippled clock.
