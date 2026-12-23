"""The web service gets the pairing password only when the user sets `remote`."""
import traceback
from unittest.mock import patch

import pytest
import requests

import hivemind_ggwave
from hivemind_ggwave import GGWave

PASSWORD = "s3cret-pairing-password"


@pytest.fixture
def web():
    """Stand-ins for the web service, the speaker and the log: no request leaves."""
    with patch.object(hivemind_ggwave.requests, "get") as get, \
            patch.object(hivemind_ggwave, "play_audio"), \
            patch.object(hivemind_ggwave, "LOG") as log:
        get.return_value.content = b"\x00\x00"
        yield get, log


@pytest.fixture
def no_ggwave_cli(tmp_path, monkeypatch):
    rx = tmp_path / "ggwave-rx"
    rx.touch()
    monkeypatch.setenv("HOME", str(tmp_path))  # nothing in ~/.local/bin
    monkeypatch.setattr(hivemind_ggwave, "which", lambda name: None)
    return {"ggwave-rx": str(rx)}


def test_a_missing_ggwave_cli_is_an_error_at_the_start(web, no_ggwave_cli):
    get, log = web

    with pytest.raises(ValueError, match=r"ggwave-cli not found.*github\.com/ggerganov/ggwave"):
        GGWave(no_ggwave_cli).emit(f"HMPSWD:{PASSWORD}")

    get.assert_not_called()
    assert PASSWORD not in str(log.mock_calls)


def test_remote_is_used_when_set_and_says_what_leaves(web, no_ggwave_cli):
    get, log = web

    GGWave({**no_ggwave_cli, "remote": True}).emit(f"HMPSWD:{PASSWORD}")

    assert get.call_args.kwargs["params"]["m"] == f"HMPSWD:{PASSWORD}"
    assert "leaves the local network" in str(log.warning.call_args_list)
    assert PASSWORD not in str(log.mock_calls)


def test_a_failed_web_request_keeps_the_password_out_of_the_error(web, no_ggwave_cli):
    get, _ = web
    # requests puts the whole URL, query included, in its error message
    get.side_effect = requests.ConnectionError(f"Max retries exceeded: /?m=HMPSWD%3A{PASSWORD}")

    with pytest.raises(OSError) as error:
        GGWave({**no_ggwave_cli, "remote": True}).emit(f"HMPSWD:{PASSWORD}")

    assert PASSWORD not in "".join(traceback.format_exception(error.value))
