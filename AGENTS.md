# AGENTS.md: hivemind-ggwave

Pairing of a HiveMind satellite by sound.

## Map

| Path | Content |
| :--- | :--- |
| `hivemind_ggwave/__init__.py` | `GGWave` transceiver, `GGWaveMaster`, `GGWaveSlave` |
| `pyproject.toml` | dependencies and the `test` extra |
| `tests/` | tests without audio |
| `docs/` | user pages, start at `docs/index.md` |

## Setup and check

```bash
uv venv --python 3.11
uv pip install --prerelease=allow -e ".[test]"
.venv/bin/pytest tests
```

The tests use stand-ins for `ggwave-rx`, `ggwave-cli`, the speaker and the web service. A live pairing needs the two programs, a microphone and a speaker.

## Rules

- Keep the prefixes `HMPSWD:`, `HMKEY:`, `HMHOST:` and their values. Installed servers and satellites pair with them.
- Keep the pairing password out of errors and debug logs. `tests/test_password_in_errors.py` checks this.
- Use the web service only when the user sets `remote`. Never make it a fallback. `tests/test_remote_opt_in.py` checks this.
- The satellite writes the shared identity file and keeps the fields that the pairing does not set. `tests/test_pairing.py` checks this.
- hivemind-core is a test dependency, not a runtime dependency. `GGWaveMaster` imports it only when it adds a client.
- The browser page is on the `gh-pages` branch, not in the package.
