"""A failure on the way to the speaker, and a debug log, never show the password."""
import logging
import socket
import sys
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from unittest.mock import patch

import pytest

import hivemind_ggwave
from hivemind_ggwave import GGWave

PASSWORD = "s3cret-pairing-password"


def test_a_ggwave_cli_that_dies_keeps_the_password_out_of_the_error(tmp_path):
    cli = tmp_path / "ggwave-cli"
    cli.write_text(f"#!{sys.executable}\nprint('Enter text:', flush=True)\ninput()\n")
    cli.chmod(0o755)

    with patch.object(hivemind_ggwave, "LOG") as log, pytest.raises(Exception) as error:
        GGWave({"ggwave-rx": str(cli), "ggwave-cli": str(cli)}).emit(f"HMPSWD:{PASSWORD}")

    shown = "".join(traceback.format_exception(error.value))
    assert PASSWORD not in shown
    assert str(cli) in str(error.value)
    assert PASSWORD not in str(log.mock_calls)


@pytest.fixture
def service(monkeypatch):
    """A stand-in for the web service on this machine; nothing else resolves."""
    queries = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            queries.append(self.path)
            self.send_response(200)
            self.send_header("Content-Length", "2")
            self.end_headers()
            self.wfile.write(b"\x00\x00")

        def log_message(self, *args):
            pass

    real = socket.getaddrinfo

    def local_only(host, *args, **kwargs):
        assert host == "127.0.0.1", f"a test must not reach {host}"
        return real(host, *args, **kwargs)

    monkeypatch.setattr(socket, "getaddrinfo", local_only)
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setattr(hivemind_ggwave, "REMOTE_URL",
                        f"http://127.0.0.1:{server.server_port}/")
    yield queries
    server.shutdown()
    server.server_close()


def test_a_debug_log_of_the_request_has_no_password(service, tmp_path, caplog):
    rx = tmp_path / "ggwave-rx"
    rx.touch()
    caplog.set_level(logging.DEBUG)

    with patch.object(hivemind_ggwave, "play_audio"), patch.object(hivemind_ggwave, "LOG") as log:
        GGWave({"ggwave-rx": str(rx), "remote": True}).emit(f"HMPSWD:{PASSWORD}")

    assert len(service) == 1 and PASSWORD in service[0]  # the service got the text
    assert PASSWORD not in caplog.text
    assert PASSWORD not in str(log.mock_calls)
