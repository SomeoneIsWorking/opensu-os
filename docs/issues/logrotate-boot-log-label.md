---
id: 40
title: logrotate fails on the boot log's label
status: investigating
symptom: logrotate.service fails daily, "stat of /var/log/boot.log failed, Permission denied"; no log is rotated.
state_items: []
tags: [selinux, plymouth]
created: 2026-12-31
updated: 2026-12-31
---

# logrotate fails on the boot log's label

Plymouth writes `/var/log/boot.log`, on the Ally with the label `var_t` instead of `plymouthd_var_log_t`, and logrotate may not look at
such a file. The log had grown to 25 MB. Relabelled there by hand on 2026-12-31, after which logrotate ran.
