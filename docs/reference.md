# Reference
<!-- agent-hint
covers: each parameter, configuration key and bus event
source: hivemind_ggwave/__init__.py
generated: no
verify: python3 -c "import re,sys;s=open('hivemind_ggwave/__init__.py').read();[sys.exit(e) for e in re.findall(r'hm\.ggwave\.\w+',open('docs/reference.md').read()) if chr(34)+e+chr(34) not in s]"
see: index.md
-->

This page lists the parameters, the configuration keys and the events.

## GGWaveMaster

| Parameter | Default | Effect |
| :--- | :--- | :--- |
| `bus` | a `FakeBus` | Bus that receives the events. |
| `pswd` | random, 16 hex characters | Pairing password. |
| `host` | the local IP address | Address that goes out with `HMHOST:`. |
| `silent_mode` | `False` | Do not play the password. To play it once, call `master.ggwave.emit("HMPSWD:" + master.pswd)`. |
| `config` | empty | Transceiver configuration. |

## GGWaveSlave

| Parameter | Default | Effect |
| :--- | :--- | :--- |
| `key` | random, 16 hex characters | Access key of the satellite. |
| `bus` | a `FakeBus` | Bus that receives the events. |
| `config` | empty | Transceiver configuration. |

## Transceiver configuration

| Key | Default | Effect |
| :--- | :--- | :--- |
| `ggwave-rx` | from `PATH`, else `~/.local/bin/ggwave-rx` | Program that listens. A missing program raises `ValueError`. |
| `ggwave-cli` | from `PATH`, else `~/.local/bin/ggwave-cli` | Program that plays. |
| `remote` | `False`, `True` when `ggwave-cli` is missing | Make the audio with the web service. |

## Bus events

| Event | Side | When |
| :--- | :--- | :--- |
| `hm.ggwave.activated` | both | the class listens |
| `hm.ggwave.deactivated` | both | `stop()` |
| `hm.ggwave.pswd_emitted` | server | the password was played |
| `hm.ggwave.key_received` | server | a key was heard |
| `hm.ggwave.client_registered` | server | the client is in the database, with `key`, `pswd`, `id`, `name` |
| `hm.ggwave.host_emitted` | server | the address was played |
| `hm.ggwave.pswd_received` | satellite | a password was heard |
| `hm.ggwave.key_emitted` | satellite | the key was played |
| `hm.ggwave.host_received` | satellite | the address was heard |
| `hm.ggwave.identity_updated` | satellite | the identity was saved |

The repository has no test suite.

---
[← Security](security.md) · [Home](index.md)
