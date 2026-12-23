# Pair a satellite
<!-- agent-hint
covers: how to run the server side and the satellite side, and how to grant access
source: hivemind_ggwave/__init__.py
generated: no
verify: grep -q '^class GGWaveMaster' hivemind_ggwave/__init__.py && grep -q '^class GGWaveSlave' hivemind_ggwave/__init__.py && sed '1,/^see:/d' docs/pairing.md | grep -q 'import GGWaveMaster$' && sed '1,/^see:/d' docs/pairing.md | grep -q 'import GGWaveSlave$' && grep -q 'hivemind-core allow-msg ovos.utterance.handle ' hivemind_ggwave/__init__.py && sed '1,/^see:/d' docs/pairing.md | grep -q '^hivemind-core allow-msg ovos.utterance.handle recognizer_loop:utterance'
see: protocol.md
-->

This page shows how to pair one satellite: the server script, the satellite, the grant of message types and the browser page.

## Before you start

- The server runs [hivemind-core](https://jarbashivemind.github.io/HiveMind-community-docs/quickstart/) 5.2.4a2 or later, with an agent plugin. Without an agent, a question gets silence.
- Each device has Python 3.11 or later, a microphone and a speaker.
- Each device has the `ggwave-rx` and `ggwave-cli` programs of [GGWave](https://github.com/ggerganov/ggwave) on the `PATH`.
- The two devices can hear each other. The [browser page](#browser-page) can play the password in place of the server. The server still needs its speaker for the address.

## Server

Install the package in the Python environment of hivemind-core:

```bash
uv pip install --prerelease=allow "hivemind-ggwave>=0.0.7a1"
```

Save this script as `pair.py`:

```python
from ovos_utils import wait_for_exit_signal

from hivemind_ggwave import GGWaveMaster

master = GGWaveMaster()
master.start()
wait_for_exit_signal()
master.stop()
```

Run `python pair.py` as the user that runs hivemind-core, so that both use the same client database.

The script does these steps:

1. It makes a random password, unless you give `pswd`.
2. It waits 5 seconds, plays `HMPSWD:<password>`, and repeats this until you stop it. With `ggwave-cli`, each play holds the loop for 5 more seconds.
3. When it hears `HMKEY:<key>`, it adds a client with that key and the password to the database. When a client with that key exists, it replaces the name and the password of that client and removes its administrator powers. The client keeps its message types.
4. It plays `HMHOST:<address>`. The address is the local IP address of the server, unless you give `host`.

Stop the script with Ctrl+C when the satellite is paired. The script accepts keys while it runs.

### Play the password on demand

With `GGWaveMaster(silent_mode=True)`, the server does not play the password. It logs this line:

```text
to enrol a new device using ggwave emit the code HMPSWD:<password>
```

Play the whole code, `HMPSWD:` included, with the [browser page](#browser-page). The server still needs `ggwave-cli`, because it plays the address.

## Satellite

### HiveMind-voice-sat

[HiveMind-voice-sat](https://github.com/JarbasHiveMind/HiveMind-voice-sat) starts the satellite side itself. On Linux, install it as follows:

```bash
uv pip install --prerelease=allow "HiveMind-voice-sat[linux]>=2.3.2a1" "hivemind-ggwave>=0.0.7a1"
hivemind-voice-sat
```

It waits for the password when you give no `--password` and its identity file holds none. After the pairing it connects to the server, unless it has an identity file of its own, `~/.config/hivemind/voice-sat/_identity.json`. The satellite then reads that file and not the paired credentials, and stops with `RuntimeError`. Move that file away before you pair. The [voice satellite page](https://jarbashivemind.github.io/HiveMind-community-docs/satellites/voice-sat/) shows the wake word and audio plugins.

### Your own program

```python
from hivemind_ggwave import GGWaveSlave

slave = GGWaveSlave()
slave.start()
slave.ggwave.join()
```

The satellite does these steps:

1. It hears `HMPSWD:<password>` and plays `HMKEY:<key>`.
2. It hears `HMHOST:<address>`.
3. It saves the password, the key and the address, then stops.

The credentials go into the shared identity file, `~/.config/hivemind/_identity.json`. `XDG_CONFIG_HOME` moves this file. The pairing creates the file when it does not exist. It replaces the password, key and address of a file that exists, and keeps the other fields.

A client that uses `NodeIdentity(app_name="...")` reads the shared file only while it has no identity file of its own.

## Grant access

A client can send no message until you grant message types to it, because hivemind-core denies by default. When the server script adds a client that has no message types, it logs this warning with the id of the client:

```text
client <id> may send no message. Grant access with: hivemind-core allow-msg ovos.utterance.handle recognizer_loop:utterance <id>
```

Run the command on the server, with the id from the log:

```bash
hivemind-core allow-msg ovos.utterance.handle recognizer_loop:utterance <id>
```

## The port

The pairing does not send a port. The satellite keeps the port of its identity file. `hivemind-voice-sat` uses port 5678 when the file has none. When the server uses another port, give it to the satellite, for example `hivemind-voice-sat --port <port>`.

## Browser page

The page <https://jarbashivemind.github.io/hivemind-ggwave> plays a text that you enter as tones. Enter the text and select **BROADCAST**. The page does not listen, so it cannot take the place of a satellite or of the server.

## If the pairing does not work

- An error at the start says `ggwave-rx not found` or `ggwave-cli not found`: install that program, or set its path in [`config`](reference.md#configuration-keys).
- The server logs `invalid ggwave payload`: it heard a message that is not an access key.
- The server script has no hivemind-core in its environment: the first key that it hears raises `ImportError`, and the server stops listening. It can still play the password. Install the package in the environment of hivemind-core and start the script again.

---
[Home](index.md) · [Protocol →](protocol.md)
