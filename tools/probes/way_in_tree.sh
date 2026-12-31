#!/usr/bin/bash
# Run in the image: every program of the way in answers inside its own small system, away from the image's libraries.
#   podman run --rm -v tools/probes/way_in_tree.sh:/probe:ro,z localhost/opensu-os:latest bash /probe
tree=$(mktemp -d)
busybox tar -xf /usr/lib/opensu-os/way-in.tar -C "$tree"
mkdir -p "$tree"/{proc,dev,saved,tmp}
touch "$tree/dev/null"
for kind in ed25519 ecdsa rsa; do ssh-keygen -q -t "$kind" -N "" -f "$tree/saved/ssh_host_${kind}_key"; done
printf 'root:x:0:0::/root:/usr/bin/bash\nsshd:x:74:74::/usr/share/empty.sshd:/bin/false\n' >"$tree/etc/passwd"
failed=0
while read -r program; do
    said=$(chroot "$tree" /usr/bin/bash -c "PATH=/usr/bin; $program" 2>&1)
    code=$?
    if ((code == 127 || code == 126)) || grep -qiE 'cannot open shared|not found|No such file' <<<"$said"; then
        echo "MISSING $program: $(head -2 <<<"$said")"
        failed=1
    fi
done <<'LIST'
sshd -t -f /etc/ssh/way-in_config
ip -V
wpa_supplicant -v
journalctl --version
systemctl --version
nsenter --version
btrfs --version
start-screen --help
setfont -V
grub2-editenv --version
awk 'BEGIN {exit 0}'
su --help
udhcpc --help
modprobe --version
findmnt --version
mount --version
chvt --help
date -r /etc/passwd +%d
pidof x
less --version
timeout 1 true
chroot --help
start-menu
LIST
((failed)) || echo "every program answers"
exit $failed
