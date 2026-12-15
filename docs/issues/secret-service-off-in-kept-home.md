---
id: 17
title: openSU's keyring attempt fails on the Ally, and its file store keeps the key
status: resolved
created: 2026-12-16
updated: 2026-12-16
---

# openSU's keyring attempt fails on the Ally, and its file store keeps the key

Seen 2026-12-16 on the Ally's boot of the image: openSU logs `[steamgriddb:warn] saved key: the
keyring: The name is not activatable`, because nothing owns `org.freedesktop.secrets` on the session
bus. The kept home's `~/.config/kwalletrc` (written 2026-03-20, on Bazzite) has
`[org.freedesktop.secrets] apiEnabled=false`, and no other keyring is installed.

Not a defect. openSU's secret store falls back to its owner-only file by design. The next log line
reads `[steamgriddb] connected, key kept in a private file`, and
`~/.config/opensu/secrets/steamgriddb-api-key` is 0600. The player does not use KDE Wallet, so
`kwalletrc` stays as it is.
