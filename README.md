# hivemind-ggwave
<!-- agent-hint
covers: what the package is, how to install it, and the two programs of a pairing
source: pyproject.toml, hivemind_ggwave/__init__.py
generated: no
verify: grep -q '^class GGWaveMaster' hivemind_ggwave/__init__.py && sed '1,/^see:/d' README.md | grep -q 'import GGWaveMaster$' && sed '1,/^see:/d' README.md | grep -q 'ggwave-rx' && grep -q 'ggwave-rx' hivemind_ggwave/__init__.py
see: docs/index.md
-->

Pair a HiveMind satellite by sound. The server and the satellite exchange a password, an access key and the server address as [GGWave](https://github.com/ggerganov/ggwave) audio tones. Your script starts the pairing on the server: hivemind-core does not start it.

## Install

Install the package on the server, in the Python environment of hivemind-core, and on the satellite:

```bash
uv pip install --prerelease=allow "hivemind-ggwave>=0.0.7a1"
```

It needs Python 3.11 or later. Each device also needs a microphone, a speaker, and the `ggwave-rx` and `ggwave-cli` programs. Build them from the [ggwave repository](https://github.com/ggerganov/ggwave) and put them on the `PATH`.

## Quickstart

On the server, save this script as `pair.py`. Run `python pair.py` as the user that runs hivemind-core, so that both use the same client database:

```python
from ovos_utils import wait_for_exit_signal

from hivemind_ggwave import GGWaveMaster

master = GGWaveMaster()
master.start()
wait_for_exit_signal()
master.stop()
```

On the satellite, start [HiveMind-voice-sat](https://github.com/JarbasHiveMind/HiveMind-voice-sat) with no stored password. It waits for the pairing. [Pair a satellite](docs/pairing.md) shows how to install it, and how to grant message types to the client. The server denies each message of the client until you do this.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Pair a satellite](docs/pairing.md) | the server, the satellite, the grant and the browser page |
| [Protocol](docs/protocol.md) | the three messages |
| [Security](docs/security.md) | who hears the password, and what the pairing does not check |
| [Reference](docs/reference.md) | parameters, configuration keys, bus events and errors |
| [HiveMind community docs: audio pairing](https://jarbashivemind.github.io/HiveMind-community-docs/concepts/discovery/) | where the pairing fits among the discovery methods |

## License

Apache-2.0
