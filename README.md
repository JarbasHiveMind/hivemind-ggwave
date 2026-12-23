# HiveMind GGWave

Zero-configuration satellite enrollment for [HiveMind](https://github.com/JarbasHiveMind/HiveMind-core)
via **data-over-sound**. Devices pair by playing and listening to short audio
tones ("audio QR codes") using the [GGWave](https://github.com/ggerganov/ggwave)
protocol — no typing IP addresses, scanning QR codes, or sharing a keyboard.

It defines the HiveMind pairing opcodes and provides the master/slave primitives.
Orchestration — when to start, how to show the code, how to register a client — is
the caller's job. [hivemind-core](https://github.com/JarbasHiveMind/HiveMind-core)
does not start pairing: you run it with a [short script](#quickstart) on the server.

## Where it sits

A new satellite has no credentials and does not know the hub's address.
HiveMind GGWave bootstraps that first contact over sound:

1. The hub (the `hivemind-core` server) shows a pairing **password**.
2. The password is transmitted as audio — emitted by the hub's speaker, or from
   the browser tool at <https://jarbashivemind.github.io/hivemind-ggwave>.
3. The satellite hears it, generates an **access key**, and sends it back over
   sound.
4. The hub registers the satellite as a client and emits its **host address**.
5. The satellite saves the credentials and connects to the hub over the normal
   encrypted HiveMind link.

After enrollment, GGWave is no longer involved — it only establishes the initial
trust.

## How it works

```
Hub (GGWaveMaster)               Satellite (GGWaveSlave)
        │                                  │
        │  HMPSWD:<password>               │
        │─────────────────────────────────▶│  (audio)
        │                                  │
        │                   HMKEY:<key>    │
        │◀─────────────────────────────────│  (audio)
        │                                  │
        │  HMHOST:<ip>                     │
        │─────────────────────────────────▶│  (audio)
        │                                  │
        │                    saves identity, connects
```

## Prerequisites

- Python 3.11+
- The `ggwave` audio codec (see [Installation](#installation)).
- Devices within audible range of each other, each with a microphone and speaker.
  The browser tool can stand in for a hub speaker, or for a satellite when pairing
  from a phone.

## Installation

```bash
pip install hivemind-ggwave
```

From source:

```bash
git clone https://github.com/JarbasHiveMind/hivemind-ggwave
cd hivemind-ggwave
pip install -e .
```

The library runs the `ggwave-rx` and `ggwave-cli` programs of
[GGWave](https://github.com/ggerganov/ggwave) for audio input and output. Build them from that repository and put them on the
`PATH`. The start fails when one of them is missing. See [`docs/microphone.md`](docs/microphone.md) for audio capture details.

A `config` with `"remote": True` makes the audio with the public web service
`https://ggwave-to-file.ggerganov.com/` instead of `ggwave-cli`. The pairing
password and the access key then leave your local network, as a URL parameter.
The library does not use the service unless you set this.

## Quickstart

The smallest path is pairing one satellite to a running hub.

1. **Start the pairing on the server.** Install `hivemind-ggwave` in the Python
   environment of `hivemind-core`, and save this script as `pair.py`:

   ```python
   from ovos_utils import wait_for_exit_signal

   from hivemind_ggwave import GGWaveMaster

   master = GGWaveMaster(silent_mode=True)
   master.start()
   wait_for_exit_signal()
   master.stop()
   ```

   Run `python pair.py` as the user that runs `hivemind-core`, so that both use
   the same client database. `ggwave-rx` must be on the `PATH`. The script logs
   a pairing code, for example `HMPSWD:ce357a6b59f6b1f9`.

2. **Emit the password.** Open <https://jarbashivemind.github.io/hivemind-ggwave>
   on a phone, enter the code, and play it. To broadcast the password from the
   server speaker instead, use `GGWaveMaster()` without `silent_mode`.

3. **Let the satellite pair.** The unpaired satellite (running `GGWaveSlave`)
   decodes the password, generates an access key, sends it back over sound, and
   receives the hub address. Pairing sends no port. When the server does not use
   port 5678, give the port to the satellite, for example
   `hivemind-voice-sat --port <port>`.

4. **Grant access.** The satellite saves its `NodeIdentity` and connects. A new
   client may send no message, because hivemind-core denies by default. The
   master logs the command that grants access, with the id of the client. Run it
   on the server:

   ```bash
   hivemind-core allow-msg ovos.utterance.handle recognizer_loop:utterance <id>
   ```

   `hivemind-core` before 5.2.4a2 takes one type in each command. Run the
   command once for each of the two types.

### Silent mode

By default the master broadcasts the password periodically. In `silent_mode` it
does not — the caller shows the code in a UI and triggers transmission on user
demand (e.g. a button press), so the password is emitted once instead of looping.
This is the recommended production flow.

## Configuration

GGWave transmission parameters are passed via a `config` dict (TX volume, GGWave
protocol id, sample rate). The master accepts the pairing password, hub host, and
the silent-mode flag. See [`docs/configuration.md`](docs/configuration.md) for the
full reference.

## Documentation

See [`docs/`](docs/index.md):

- [Pairing protocol](docs/protocol.md) — the opcodes and handshake.
- [Master and slave](docs/master_slave.md) — the enrollment primitives.
- [Configuration](docs/configuration.md) — parameters and silent mode.
- [Microphone / audio](docs/microphone.md) — audio capture requirements.

## License

Apache-2.0
