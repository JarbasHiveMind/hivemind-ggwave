# AGENTS.md: hivemind-ggwave

Pairing of a HiveMind satellite by sound.

## Map

| Path | Content |
| :--- | :--- |
| `hivemind_ggwave/__init__.py` | `GGWave` transceiver, `GGWaveMaster`, `GGWaveSlave` |
| `requirements.txt` | dependencies, read by `pyproject.toml` |
| `docs/` | user pages, start at `docs/index.md` |

## Setup and check

```bash
uv venv --python 3.11
uv pip install --prerelease=allow -e .
uv run python -c "import hivemind_ggwave"
```

The repository has no tests. A check without audio uses shell scripts in place of `ggwave-rx` and `ggwave-cli`, set in `config`.

## Rules

- Keep the prefixes `HMPSWD:`, `HMKEY:`, `HMHOST:` and their values. Deployed devices pair with them.
- Do not send a pairing message off the device in added code.
- The browser page is on the `gh-pages` branch, not in the package.
