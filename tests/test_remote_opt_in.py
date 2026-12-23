"""The web service gets the pairing password only when the user sets `remote`."""
import traceback
from unittest.mock import patch
from urllib.error import URLError
from urllib.parse import parse_qs, urlsplit

import pexpect
import pytest

import hivemind_ggwave
from hivemind_ggwave import GGWave, GGWaveSlave

PASSWORD = "s3cret-pairing-password"


@pytest.fixture
def web():
    """Stand-ins for the web service, the speaker and the log: no request leaves."""
    with patch.object(hivemind_ggwave, "urlopen") as get, \
            patch.object(hivemind_ggwave, "play_audio"), \
            patch.object(hivemind_ggwave, "LOG") as log:
        get.return_value.__enter__.return_value.read.return_value = b"\x00\x00"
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

    query = parse_qs(urlsplit(get.call_args.args[0]).query)
    assert query["m"] == [f"HMPSWD:{PASSWORD}"]
    assert "leaves the local network" in str(log.warning.call_args_list)
    assert PASSWORD not in str(log.mock_calls)


def test_a_failed_web_request_keeps_the_password_out_of_the_error(web, no_ggwave_cli):
    get, _ = web
    # an error of the request can name the whole URL, query included
    get.side_effect = URLError(f"failed: /?m=HMPSWD%3A{PASSWORD}")

    with pytest.raises(OSError) as error:
        GGWave({**no_ggwave_cli, "remote": True}).emit(f"HMPSWD:{PASSWORD}")

    assert PASSWORD not in "".join(traceback.format_exception(error.value))


def test_the_satellite_does_not_log_what_it_hears(web, no_ggwave_cli):
    _, log = web
    slave = GGWaveSlave(key="paired-key", config={**no_ggwave_cli, "remote": True})
    slave.ggwave.debug = True
    heard = [f"Received sound data successfully: '{text}'\r\n".encode()
             for text in (f"HMPSWD:{PASSWORD}", f"hmpswd:{PASSWORD}")]

    with patch.object(hivemind_ggwave.pexpect, "spawn") as spawn, \
            patch.object(slave.ggwave, "emit"):
        spawn.return_value.readline.side_effect = heard + [pexpect.exceptions.EOF("")]
        slave.ggwave.run()

    assert slave.pswd == PASSWORD
    assert "password received" in str(log.info.call_args_list)
    assert PASSWORD not in str(log.mock_calls)
