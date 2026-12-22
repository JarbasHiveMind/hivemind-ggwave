# Pairing protocol
<!-- agent-hint
covers: the three messages of a pairing and their order
source: hivemind_ggwave/__init__.py
generated: no
verify: grep -q '"HMKEY:"' hivemind_ggwave/__init__.py && grep -q '"HMPSWD:"' hivemind_ggwave/__init__.py && grep -q '"HMHOST:"' hivemind_ggwave/__init__.py
see: security.md
-->

This page lists the messages of a pairing.

Each message is a short text: a prefix, then the value.

| Message | From | Value |
| :--- | :--- | :--- |
| `HMPSWD:` | server | the pairing password |
| `HMKEY:` | satellite | the access key that the satellite made |
| `HMHOST:` | server | the address of the server |

```mermaid
sequenceDiagram
    participant M as Server
    participant S as Satellite
    M->>S: HMPSWD:<password>
    S->>M: HMKEY:<key>
    Note over M: add the client
    M->>S: HMHOST:<address>
    Note over S: save the identity
```

The satellite adds `ws://` to an address without a scheme. It keeps the port of the identity file. After the pairing, the satellite connects with a normal HiveMind client, and GGWave has no further part.

---
[← Pair a satellite](pairing.md) · [Home](index.md) · [Security →](security.md)
