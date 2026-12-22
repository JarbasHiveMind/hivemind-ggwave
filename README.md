# hivemind-ggwave
<!-- agent-hint
covers: what the package is, what works, and how to install it
source: pyproject.toml, hivemind_ggwave/__init__.py
generated: no
verify: grep -q '"HMKEY:"' hivemind_ggwave/__init__.py && sed '1,/-->/d' README.md | grep -q 'ggwave-rx' && grep -q 'ggwave-rx' hivemind_ggwave/__init__.py
see: docs/index.md
-->

Pair a HiveMind satellite by sound. The server and the satellite exchange a password, an access key and the server address as [GGWave](https://github.com/ggerganov/ggwave) audio tones.

**Pairing does not finish with hivemind-core 5.4.1a1.** The server side fails to register the client of the satellite ([issue 18](https://github.com/JarbasHiveMind/hivemind-ggwave/issues/18)).

## Install

```bash
uv venv --python 3.12
uv pip install --prerelease=allow hivemind-ggwave setuptools
```

The package imports `distutils`, so Python 3.12 and later need `setuptools` ([issue 19](https://github.com/JarbasHiveMind/hivemind-ggwave/issues/19)). Each device also needs the `ggwave-rx` program, a microphone and a speaker. Build `ggwave-rx` and `ggwave-cli` from the [ggwave repository](https://github.com/ggerganov/ggwave).

## Quickstart

On the satellite, give the shared identity file first, then wait for the password:

```python
from hivemind_ggwave import GGWaveSlave

slave = GGWaveSlave()
slave.start()
slave.ggwave.join()
```

[Pair a satellite](docs/pairing.md) shows both sides.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Pair a satellite](docs/pairing.md) | the server side, the satellite side and the browser page |
| [Protocol](docs/protocol.md) | the three messages |
| [Security](docs/security.md) | who hears the password, and what the pairing cannot do |
| [Reference](docs/reference.md) | parameters, configuration keys and bus events |

## License

Apache-2.0
