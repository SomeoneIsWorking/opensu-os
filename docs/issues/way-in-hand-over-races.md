---
id: 42
title: Nobody gets in when the way in and the system take the network or the ssh port in the wrong order
status: investigating
symptom: in the virtual machine, a start with one service broken lets somebody in on one run and nobody on the next
state_items: []
tags: [start, network, ssh]
created: 2027-01-01
updated: 2027-01-01
---

# Nobody gets in when the way in and the system take the network or the ssh port in the wrong order

Found 2027-01-01 by `tools/disk_vm.py proof`, from the journals of starts nobody got into. Three faults:

- `way-in yield` looked for the mark that the way in has the network, which the way in set only after it had it. NetworkManager could start in
  between, get its lease, and then lose the link when the way in put it down. Now the way in marks first and looks after, as `yield` does.
- `sshd.service` is held back by a mark the way in set when its own sshd ran, and took away in the pause between the initramfs and the system. The
  system's sshd could start in that pause, and it turns people away until the start is over. The mark `way-in-has-ssh` now stays from the
  initramfs on.
- Without D-Bus firewalld runs but does not answer. `way-in-save` took that for a closed port 22, deleted what was saved, and the way in closed.
  Now what was saved stays when the firewall cannot be asked.
