#!/usr/bin/bash
# How far the start is, every 10 s, and once the session's target is reached what was slow, timed out or failed.
report() {
    echo "== $(cut -d' ' -f1 /proc/uptime) s: $1"
}
report "the probe runs"
journalctl -b -k --no-pager -g 'opensu-os:' | cat
ls /run/systemd/generator/service.d 2>/dev/null
until systemctl is-active -q multi-user.target; do
    report "sysinit $(systemctl is-active sysinit.target), waiting: $(systemctl list-jobs --no-legend | awk '$4 == "running" {printf "%s ", $2}')"
    sleep 10
done
report "multi-user.target reached"
systemd-analyze blame --no-pager | head -8
journalctl -b --no-pager -o short-monotonic -g 'timed out|Failed with result|SIGABRT' | tail -20
until [[ -e /run/opensu-os/started ]]; do sleep 1; done
sleep 5
report "started; nsresourced: $(systemctl is-active systemd-nsresourced.socket) $(systemctl is-active systemd-nsresourced.service)"
systemctl --failed --no-legend --no-pager
report done
