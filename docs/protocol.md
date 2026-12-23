# Pairing protocol
<!-- agent-hint
covers: the three messages of a pairing and their order
source: hivemind_ggwave/__init__.py
generated: no
verify: for p in $(sed '1,/^see:/d' docs/protocol.md | grep -oE 'HM[A-Z]+:' | sort -u); do grep -qF "\"$p\"" hivemind_ggwave/__init__.py || exit 1; done
see: security.md
-->

This page lists the messages of a pairing and what each side does with them.

Each message is a short text: a prefix, then the value.

| Message | From | Value |
| :--- | :--- | :--- |
| `HMPSWD:` | server | the pairing password |
| `HMKEY:` | satellite | the access key of the satellite |
| `HMHOST:` | server | the address of the server |

```mermaid
sequenceDiagram
    participant M as Server
    participant S as Satellite
    M->>S: HMPSWD: password
    S->>M: HMKEY: access key
    Note over M: add the client
    M->>S: HMHOST: address
    Note over S: save the identity
```

The server acts only on `HMKEY:`. The satellite acts on `HMPSWD:` and `HMHOST:`. It saves nothing when an `HMHOST:` arrives before a password.

The satellite adds `ws://` to an address that does not start with `ws://` or `wss://`. To send a `wss://` address, give it as `host` to `GGWaveMaster`.

The three messages carry the credentials only. After the pairing, the satellite connects with a HiveMind client, and GGWave has no further part.

---
[← Pair a satellite](pairing.md) · [Home](index.md) · [Security →](security.md)
