# hivemind-ggwave documentation
<!-- agent-hint
covers: the reading order of the docs and one line for each page
source: docs/
generated: no
verify: diff <(ls docs/*.md | grep -v index.md | xargs -n1 basename | sort) <(grep -o '([a-z0-9-]*\.md)' docs/index.md | tr -d '()' | sort -u)
see: ../README.md
-->

Pair a satellite with a HiveMind server by sound, with no password to type on the satellite. The package gives the classes `GGWaveMaster` for the server and `GGWaveSlave` for the satellite. It has no command of its own.

A pairing takes three audio messages: the password, the access key and the server address.

## Quickstart

```bash
uv pip install --prerelease=allow "hivemind-ggwave>=0.0.7a1"
```

Then follow [Pair a satellite](pairing.md).

## Pages

| Page | What you get there |
| :--- | :--- |
| [Pair a satellite](pairing.md) | the server, the satellite, the grant and the browser page |
| [Protocol](protocol.md) | the three messages |
| [Security](security.md) | who hears the password, and what the pairing does not check |
| [Reference](reference.md) | parameters, configuration keys, bus events and errors |
