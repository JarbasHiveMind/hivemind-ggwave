# Reference
<!-- agent-hint
covers: the parameters of GGWaveMaster and GGWaveSlave, each configuration key, bus event and error
source: hivemind_ggwave/__init__.py
generated: no
verify: for e in $(grep -oE 'hm\.ggwave\.[a-z_]+' docs/reference.md | sort -u); do grep -qF "\"$e\"" hivemind_ggwave/__init__.py || exit 1; done
see: index.md
-->

This page lists the two pairing classes, `GGWaveMaster` and `GGWaveSlave`, with their parameters, the configuration keys, the events and the errors.

## GGWaveMaster

`GGWaveMaster(bus=None, pswd=None, host=None, silent_mode=False, config=None)` is the server side. It is a thread: call `start()`, and call `stop()` to end the pairing.

| Parameter | Default | Effect |
| :--- | :--- | :--- |
| `bus` | a `FakeBus` | Bus that receives the events. |
| `pswd` | random, 16 hex characters | Pairing password. The default is set after `start()`. |
| `host` | the local IP address, else `127.0.0.1` | Address that goes out with `HMHOST:`. |
| `silent_mode` | `False` | Do not play the password. |
| `config` | empty | [Configuration keys](#configuration-keys). |

The master stores each client in the database of hivemind-core with the name `HiveMind-Node-<n>`.

In `silent_mode`, your program can play the password itself with `master.ggwave.emit("HMPSWD:" + master.pswd)`. Do this after the `hm.ggwave.activated` event.

## GGWaveSlave

`GGWaveSlave(key=None, bus=None, config=None)` is the satellite side. Call `start()` to listen. It stops itself after it saves the identity. `slave.ggwave.join()` waits for that. `stop()` clears `key` and `pswd`.

| Parameter | Default | Effect |
| :--- | :--- | :--- |
| `key` | random, 16 hex characters | Access key of the satellite. |
| `bus` | a `FakeBus` | Bus that receives the events. |
| `config` | empty | [Configuration keys](#configuration-keys). |

## Configuration keys

Give the same keys to `GGWaveMaster` or `GGWaveSlave` in the `config` dict.

| Key | Default | Effect |
| :--- | :--- | :--- |
| `ggwave-rx` | from `PATH`, else `~/.local/bin/ggwave-rx` | Path of the program that listens. |
| `ggwave-cli` | from `PATH`, else `~/.local/bin/ggwave-cli` | Path of the program that plays. |
| `remote` | `False` | Make the audio with the [web service](security.md#remote-audio), not with `ggwave-cli`. An audio player on the device plays it. |

There is no key for the volume or for the GGWave protocol.

## Bus events

| Event | Side | When |
| :--- | :--- | :--- |
| `hm.ggwave.activated` | both | the pairing starts |
| `hm.ggwave.deactivated` | both | `stop()` |
| `hm.ggwave.pswd_emitted` | server | the server played the password in its loop |
| `hm.ggwave.key_received` | server | the server heard a key |
| `hm.ggwave.client_registered` | server | the client is in the database. Its data has `key`, `pswd`, `id` and `name` |
| `hm.ggwave.host_emitted` | server | the server played the address |
| `hm.ggwave.pswd_received` | satellite | the satellite heard a password |
| `hm.ggwave.key_emitted` | satellite | the satellite played the key |
| `hm.ggwave.host_received` | satellite | the satellite heard an address |
| `hm.ggwave.identity_updated` | satellite | the satellite saved the identity |

## Errors

| Error | Cause |
| :--- | :--- |
| `ValueError` | `ggwave-rx` is missing, or `ggwave-cli` is missing and `remote` is off. |
| `ChildProcessError` | `ggwave-cli` failed while it played. |
| `ConnectionError` | The request to the web service failed. |
| `SyntaxError` | The web service did not accept the request. |

The text of these errors does not hold the message that the device tried to play.

---
[← Security](security.md) · [Home](index.md)
