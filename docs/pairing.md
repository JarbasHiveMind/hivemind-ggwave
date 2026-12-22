# Pair a satellite
<!-- agent-hint
covers: how to run the server side and the satellite side
source: hivemind_ggwave/__init__.py
generated: no
verify: grep -q 'def __init__(self, bus=None, pswd=None, host=None, silent_mode=False, config=None)' hivemind_ggwave/__init__.py && grep -q 'def __init__(self, key=None, bus=None, config=None)' hivemind_ggwave/__init__.py
see: protocol.md
-->

This page shows the two programs of a pairing and the browser page.

**Pairing does not finish with hivemind-core 5.4.1a1.** The server side fails to register the client of the satellite ([issue 18](https://github.com/JarbasHiveMind/hivemind-ggwave/issues/18)).

## Server

Run this on the machine of hivemind-core:

```python
from hivemind_ggwave import GGWaveMaster

master = GGWaveMaster(silent_mode=True)
master.start()
master.ggwave.join()
```

With `silent_mode` the log shows the code to send, and the server does not play it:

```text
to enrol a new device using ggwave emit the code HMPSWD:secretpass123
```

Without `silent_mode` the server plays the code every 5 seconds. When it hears the key of a satellite, it adds the client to the database. With hivemind-core 5.4.1a1 that step stops with:

```text
TypeError: ClientDatabase.add_client() got an unexpected keyword argument 'crypto_key'
```

## Satellite

The satellite writes the credentials into the shared identity file. It cannot create that file ([issue 21](https://github.com/JarbasHiveMind/hivemind-ggwave/issues/21)). Create it first. The pairing replaces the password, key and address in it.

```bash
hivemind-client --shared set-identity --key placeholder --password 'a-long-temporary-password-42' --host 127.0.0.1
```

```python
from hivemind_ggwave import GGWaveSlave

slave = GGWaveSlave()
slave.start()
slave.ggwave.join()
```

The satellite hears `HMPSWD:`, plays its key, waits for `HMHOST:`, saves the identity and stops. A run with stand-in `ggwave-rx` and `ggwave-cli` scripts, with no audio, logs:

```text
ggwave password received: secretpass123
ggwave host received: 192.0.2.10
identity saved: /home/user/.config/hivemind/_identity.json
```

## Browser page

The page <https://jarbashivemind.github.io/hivemind-ggwave> plays a text that you enter as tones. Use it on a phone when the server has no speaker: enter the whole code, with `HMPSWD:`. The page does not listen, so it cannot take the place of a satellite.

---
[Home](index.md) · [Protocol →](protocol.md)
