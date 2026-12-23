"""The server side of the pairing stores the satellite in hivemind-core."""
from unittest.mock import patch

from hivemind_core.database import ClientDatabase

import hivemind_ggwave
from hivemind_ggwave import GGWaveMaster

KEY = "paired-access-key"
PASSWORD = "pinned-horse-battery-staple-92"


def test_pairing_registers_the_client(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    binary = tmp_path / "ggwave"
    binary.touch()
    master = GGWaveMaster(pswd=PASSWORD, host="192.0.2.7",
                          config={"ggwave-rx": str(binary), "ggwave-cli": str(binary)})
    registered, sent = [], []
    master.bus.on("hm.ggwave.client_registered", registered.append)
    master.ggwave.emit = sent.append
    master.ggwave.running = True

    with patch.object(hivemind_ggwave.LOG, "warning") as warning:
        master.handle_key(KEY)

    with ClientDatabase() as db:
        client = db.get_client_by_api_key(KEY)
    assert client.password == PASSWORD
    assert registered[0].data["id"] == client.client_id
    assert registered[0].data["name"] == client.name
    assert sent == ["HMHOST:192.0.2.7"]
    # a new client may send nothing, so the operator gets the command
    assert warning.call_args.args[0].endswith(
        "hivemind-core allow-msg ovos.utterance.handle "
        f"recognizer_loop:utterance {client.client_id}")

    with ClientDatabase() as db:
        client.allowed_types = ["recognizer_loop:utterance"]
        db.update_item(client)
    with patch.object(hivemind_ggwave.LOG, "warning") as warning:
        master.handle_key(KEY)
    assert not warning.called
