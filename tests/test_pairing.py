"""Pairing on the satellite saves the credentials in the shared identity file."""
import json

import pytest

from hivemind_ggwave import GGWaveSlave


@pytest.fixture
def shared_file(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    return tmp_path / "config" / "hivemind" / "_identity.json"


@pytest.fixture
def slave(tmp_path):
    """A satellite that has the password and waits for the host, without audio."""
    binary = tmp_path / "ggwave"
    binary.touch()
    slave = GGWaveSlave(key="paired-key",
                        config={"ggwave-rx": str(binary), "ggwave-cli": str(binary)})
    slave.ggwave.running = True
    slave.pswd = "paired-password"
    return slave


def test_pairing_creates_the_shared_identity(shared_file, slave):
    slave.handle_host("192.0.2.7")

    saved = json.loads(shared_file.read_text())
    assert saved["password"] == "paired-password"
    assert saved["access_key"] == "paired-key"
    assert saved["default_master"] == "ws://192.0.2.7"
    assert not slave.ggwave.running


def test_pairing_overwrites_only_the_credentials_of_an_identity(shared_file, slave):
    shared_file.parent.mkdir(parents=True)
    old = {"password": "old-password", "access_key": "old-key",
           "default_master": "ws://198.51.100.1", "name": "kitchen",
           "pinned_noise_keys": {"198.51.100.1:5678": "ab" * 32}}
    shared_file.write_text(json.dumps(old))

    slave.handle_host("wss://192.0.2.7")

    assert json.loads(shared_file.read_text()) == {
        **old, "password": "paired-password", "access_key": "paired-key",
        "default_master": "wss://192.0.2.7"}
