# Security
<!-- agent-hint
covers: who learns the password, what the pairing does not check, and what is logged
source: hivemind_ggwave/__init__.py
generated: no
verify: host=$(sed '1,/^see:/d' docs/security.md | grep -oE 'ggwave-to-file\.[a-z]+\.com' | head -1) && test -n "$host" && grep -F 'REMOTE_URL = ' hivemind_ggwave/__init__.py | grep -qF "$host/"
see: reference.md
-->

This page states what the pairing protects and what it does not.

Sound is not a private channel. Pair only when you can see who is near.

## What the pairing does not do

- It does not encrypt. Each device and recorder in range hears the password and the access key.
- It does not check who sends the key. The server registers each key that it hears.
- It does not stop after one satellite. The server takes keys until your program calls `stop()`.
- It does not give each satellite its own password. All satellites that pair with one run of the server get the same password.
- It does not prove the address. The satellite accepts the `HMHOST:` that it hears.

If you give your own `pswd`, use a strong one. The pairing does not check its strength.

## Remote audio

With `remote` in the `config`, the device does not use `ggwave-cli`. It sends each message that it plays to `https://ggwave-to-file.ggerganov.com/`, as a URL parameter, to make the audio. On the server, this includes the password, unless `silent_mode` is on. On the satellite this includes the access key. The log shows a warning at the start.

`remote` is off unless you set it. Without it, a device with no `ggwave-cli` stops at the start.

## Logs and events

- With `silent_mode`, the server writes the password to the log at the INFO level.
- The server writes each access key that it registers to the log at the INFO level.
- The satellite does not write the password to the log.
- The bus event `hm.ggwave.client_registered` carries the access key and the password. Do not send that bus to a place that must not have them.

---
[← Protocol](protocol.md) · [Home](index.md) · [Reference →](reference.md)
