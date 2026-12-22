# hivemind-ggwave documentation
<!-- agent-hint
covers: the reading order of the docs and one line for each page
source: docs/
generated: no
verify: diff <(ls docs/*.md | grep -v index.md | xargs -n1 basename | sort) <(grep -o '([a-z0-9-]*\.md)' docs/index.md | tr -d '()' | sort -u)
see: ../README.md
-->

Pair a satellite with a HiveMind server by sound. The package gives two classes, `GGWaveMaster` and `GGWaveSlave`. It has no command and hivemind-core does not start them: your program does.

**Pairing does not finish with hivemind-core 5.4.1a1.** The server side fails to register the client of the satellite ([issue 18](https://github.com/JarbasHiveMind/hivemind-ggwave/issues/18)).

## Quickstart

```bash
uv venv --python 3.12
uv pip install --prerelease=allow hivemind-ggwave setuptools
```

## Pages

| Page | What you get there |
| :--- | :--- |
| [Pair a satellite](pairing.md) | the server side, the satellite side and the browser page |
| [Protocol](protocol.md) | the three messages |
| [Security](security.md) | who hears the password, and what the pairing cannot do |
| [Reference](reference.md) | parameters, configuration keys and bus events |
