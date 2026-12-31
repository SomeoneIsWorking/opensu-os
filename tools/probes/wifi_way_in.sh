#!/usr/bin/bash
# Run as root in a VM whose start failed: is the way in reachable over Wi-Fi alone? One simulated radio is the access point, in a
# network of its own, and asks the address it gave the other for its ssh greeting. Its network is the one tools/disk_vm.py saved.
modprobe mac80211_hwsim radios=2 || exit 1
ip netns add air
for ((i = 0; i < 50; i++)); do [[ -e /sys/class/net/wlan1 ]] && break; sleep 0.1; done
iw phy "$(</sys/class/net/wlan1/phy80211/name)" set netns name air || exit 1
air() { ip netns exec air "$@"; }
work=$(mktemp -d)
cat >"$work/ap" <<'AP'
network={
    ssid="way in test"
    mode=2
    frequency=2412
    key_mgmt=WPA-PSK
    proto=RSN
    pairwise=CCMP
    psk="not a real password"
}
AP
air ip link set lo up
air ip link set wlan1 up
air wpa_supplicant -B -i wlan1 -c "$work/ap" >"$work/ap.log"
air ip addr add 192.168.77.1/24 dev wlan1
printf 'start 192.168.77.50\nend 192.168.77.50\ninterface wlan1\nlease_file %s/leases\noption subnet 255.255.255.0\n' "$work" >"$work/dhcp"
touch "$work/leases"
air busybox udhcpd -f "$work/dhcp" >"$work/dhcp.log" 2>&1 </dev/null &
trap 'kill $(ip netns pids air)' EXIT
for ((i = 0; i < 60; i++)); do
    said=$(air timeout 2 bash -c 'exec 3<>/dev/tcp/192.168.77.50/22 && read -r line <&3 && echo "$line"' 2>/dev/null)
    [[ $said == SSH-* ]] && echo "over Wi-Fi after $i s: $said" && exit 0
    sleep 1
done
echo "NOT over Wi-Fi"
cat "$work"/*.log
ip addr show wlan0
exit 1
