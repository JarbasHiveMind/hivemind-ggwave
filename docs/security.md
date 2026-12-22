# Security
<!-- agent-hint
covers: who learns the password and what the pairing does not check
source: hivemind_ggwave/__init__.py
generated: no
verify: grep -q 'ggwave-to-file.ggerganov.com' hivemind_ggwave/__init__.py && grep -q 'ggwave-to-file.ggerganov.com' docs/security.md
see: reference.md
-->

This page states what the pairing protects and what it does not.

Sound is not a private channel. Pair only when you can see who is near.

## What this pairing cannot do

- It does not encrypt. Each device and recorder in range hears the password and the key.
- It does not check who sends the key. The server registers each key that it hears, so a person in range who has the password can add a client.
- It does not stop after one satellite. The server takes keys until your program calls `stop()`.
- It does not prove the address. A person in range can send `HMHOST:` to a waiting satellite.

## The password leaves the network with remote audio

With `remote`, `emit` sends the message, password included, to `https://ggwave-to-file.ggerganov.com/` to make the audio. `remote` turns on without your request when `ggwave-cli` is not found, and the log shows one warning ([issue 20](https://github.com/JarbasHiveMind/hivemind-ggwave/issues/20)). Install `ggwave-cli` on each device that pairs.

## Logs

The satellite logs the password at the INFO level. The server logs it at the same level in `silent_mode`.

---
[← Protocol](protocol.md) · [Home](index.md) · [Reference →](reference.md)
