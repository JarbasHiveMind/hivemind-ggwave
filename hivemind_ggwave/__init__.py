import os
import time
import wave
from http.client import HTTPException
from os.path import isfile, expanduser
from shutil import which
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.parse import urlencode
from urllib.request import urlopen

import pexpect
from hivemind_bus_client.identity import NodeIdentity
from json_database import JsonConfigXDG
from ovos_utils.log import LOG
from ovos_utils.messagebus import FakeBus, Message
from ovos_utils.network_utils import get_ip
from ovos_utils.sound import play_audio
from ovos_utils.xdg_utils import xdg_config_home


REMOTE_URL = "https://ggwave-to-file.ggerganov.com/"


class GGWave(Thread):
    """
    - master emits a password via ggwave (periodically until an access key is received)
    - devices wanting to connect grab password, generate an access key and send it via ggwave
    - master adds a client with key + password, send an ack (containing host) via ggwave
    - slave devices keep emitting message until they get the ack (then connect to received host)
    """

    def __init__(self, config=None, callbacks=None, debug=False):
        super().__init__(daemon=True)
        self.config = config or {}
        self.debug = debug
        self.rx = self.config.get("ggwave-rx") or \
                  which("ggwave-rx") or \
                  expanduser("~/.local/bin/ggwave-rx")
        self.tx = self.config.get("ggwave-cli") or \
                  which("ggwave-cli") or \
                  expanduser("~/.local/bin/ggwave-cli")
        if not isfile(self.rx):
            raise ValueError(f"ggwave-rx not found in {self.rx}, "
                             f"please install from https://github.com/ggerganov/ggwave")

        self.OPCODES = callbacks or {}

        self.running = False
        self.remote = self.config.get("remote", False)
        if self.remote:
            LOG.warning("remote is set: the pairing password leaves the local "
                        f"network, as a URL parameter to {REMOTE_URL}")
        elif not isfile(self.tx):
            raise ValueError(f"ggwave-cli not found in {self.tx}, please install "
                             "it from https://github.com/ggerganov/ggwave")

    def stop(self):
        self.running = False

    def run(self):
        self.running = True
        child = pexpect.spawn(self.rx)
        marker = "Received sound data successfully: "
        while self.running:
            try:
                txt = child.readline().decode("utf-8").strip()
                if self.debug and txt in ["Receiving sound data ...",
                           "Analyzing captured data .."]:
                    LOG.debug(txt)
                if txt.startswith(marker):
                    payload = txt.split(marker)[-1][1:-1]
                    for opcode, handler in self.OPCODES.items():
                        if payload.startswith(opcode):
                            p = payload.split(opcode, 1)[-1]
                            if self.debug:
                                LOG.debug(f"OPCODE: {opcode}")
                            handler(p)
                            break
                    else:
                       LOG.error("invalid ggwave payload")
            except pexpect.exceptions.EOF:
                # exited
                LOG.debug("Exited ggwave-rx process")
                break
            except pexpect.exceptions.TIMEOUT:
                # nothing happened for a while
                pass
            except KeyboardInterrupt:
                break
        child.close(True)

    def handle_host(self, payload):
        pass

    def handle_key(self, payload):
        pass

    def handle_pswd(self, payload):
        pass

    def emit(self, payload):
        if self.remote:
            # the payload has the password: keep it out of the file name
            with TemporaryDirectory() as tmp:
                wav = self.encode2wave(payload, f"{tmp}/ggwave.wav")
                play_audio(wav).wait()
        else:
            try:
                p = pexpect.spawn(f"{self.tx}")
                p.expect("Enter text:")
                p.sendline(payload + "\n")
                p.expect("Enter text:")
                time.sleep(5)
                p.close(True)
            except pexpect.ExceptionPexpect as e:
                # the text of the error has the terminal echo of the payload
                raise ChildProcessError(f"{self.tx} failed: "
                                        f"{type(e).__name__}") from None

    def encode2wave(self, message: str,
                    wav_path: str,
                    protocolId: int = 1,
                    sampleRate: float = 48000,
                    volume: int = 50,
                    payloadLength: int = -1,
                    useDSS: int = 0):
        params = {
            'm': message,  # message to encode
            'p': protocolId,  # transmission protocol to use
            's': sampleRate,  # output sample rate
            'v': volume,  # output volume
            'l': payloadLength,  # if positive - use fixed-length encoding
            'd': useDSS,  # if positive - use DSS
        }

        # the service takes the text in the URL only; urllib does not log URLs
        try:
            with urlopen(f"{REMOTE_URL}?{urlencode(params)}") as response:
                audio = response.read()
        except (OSError, HTTPException) as e:
            # the error can hold the URL, and so the password
            raise ConnectionError(f"request to {REMOTE_URL} failed: "
                                  f"{type(e).__name__}") from None
        if b'Usage: ggwave-to-file' in audio:
            raise SyntaxError('Request failed')

        with wave.open(wav_path, 'wb') as f:
            f.setnchannels(1)
            f.setframerate(sampleRate)
            f.setsampwidth(2)
            f.writeframes(audio)
        return wav_path


class GGWaveMaster(Thread):
    """ run on hivemind-core device
    when loading this class share self.bus to react to events if needed
    eg, start/stop on demand

    if in silent mode the password is assumed to be transmited out of band
    might be a string emitted by the user with another ggwave implementation
    """

    def __init__(self, bus=None, pswd=None, host=None, silent_mode=False, config=None):
        super().__init__(daemon=True)
        self.bus = bus or FakeBus()
        self.host = host
        self.pswd = pswd

        callbacks = {
            "HMKEY:": self.handle_key
        }

        self.ggwave = GGWave(config, callbacks)
        self.ggwave.handle_key = self.handle_key

        # if in silent mode the password is assumed to be transmited out of band
        # might be a string emited by the user with another ggwave implementation
        self.silent_mode = silent_mode

    def add_client(self, access_key):

        from hivemind_core.database import ClientDatabase

        with ClientDatabase() as db:
            name = f"HiveMind-Node-{db.total_clients()}"
            db.add_client(name, access_key, password=self.pswd)

            # verify
            user = db.get_client_by_api_key(access_key)
            node_id = user.client_id

            LOG.info(f"Credentials added to database! {access_key}")
            if not user.allowed_types:
                LOG.warning(
                    f"client {node_id} may send no message. Grant access with: "
                    "hivemind-core allow-msg ovos.utterance.handle "
                    f"recognizer_loop:utterance {node_id}")

        self.bus.emit(Message("hm.ggwave.client_registered",
                              {"key": access_key,
                               "pswd": self.pswd,
                               "id": node_id,
                               "name": name}))

    def run(self):
        self.ggwave.start()
        LOG.info("ggwave activated")
        self.pswd = self.pswd or os.urandom(8).hex()
        self.host = self.host or get_ip()
        self.bus.emit(Message("hm.ggwave.activated"))
        if self.silent_mode:
            LOG.info(f"to enrol a new device using ggwave emit the code HMPSWD:{self.pswd}")
        while self.ggwave.running:
            time.sleep(5)
            if not self.silent_mode:
                LOG.info("broadcasting password")
                self.ggwave.emit(f"HMPSWD:{self.pswd}")
                self.bus.emit(Message("hm.ggwave.pswd_emitted"))

    def stop(self):
        self.ggwave.stop()
        self.bus.emit(Message("hm.ggwave.deactivated"))
        LOG.info("ggwave deactivated")

    def handle_key(self, payload):
        if self.ggwave.running:
            self.bus.emit(Message("hm.ggwave.key_received"))
            self.add_client(payload)
            self.ggwave.emit(f"HMHOST:{self.host}")
            self.bus.emit(Message("hm.ggwave.host_emitted"))


class GGWaveSlave:
    """ run on satellite devices
    when loading this class share self.bus to react to events if needed,
    eg connect once entity created """

    def __init__(self, key=None, bus=None, config=None):
        self.bus = bus or FakeBus()
        self.pswd = None
        self.key = key or os.urandom(8).hex()
        callbacks = {
            "HMPSWD:": self.handle_pswd,
            "HMHOST:": self.handle_host
        }
        self.ggwave = GGWave(config, callbacks)

    def start(self):
        self.ggwave.start()
        self.bus.emit(Message("hm.ggwave.activated"))
        LOG.info("ggwave activated")

    def stop(self):
        self.ggwave.stop()
        self.pswd = None
        self.key = None
        self.bus.emit(Message("hm.ggwave.deactivated"))
        LOG.info("ggwave deactivated")

    def handle_pswd(self, payload):
        LOG.info("ggwave password received")
        if self.ggwave.running:
            self.pswd = payload
            self.bus.emit(Message("hm.ggwave.pswd_received"))
            self.ggwave.emit(f"HMKEY:{self.key}")
            self.bus.emit(Message("hm.ggwave.key_emitted"))

    def handle_host(self, payload):
        if self.ggwave.running:
            host = payload
            LOG.info(f"ggwave host received: {payload}")
            self.bus.emit(Message("hm.ggwave.host_received"))
            if host and self.pswd and self.key:
                # pairing provisions the device, so it names the shared file:
                # NodeIdentity() does not create it
                identity = NodeIdentity(identity_file=JsonConfigXDG(
                    "_identity", subfolder="hivemind",
                    xdg_folder=str(xdg_config_home())))
                identity.password = self.pswd
                identity.access_key = self.key
                if not host.startswith("ws://") and not host.startswith("wss://"):
                    host = "ws://" + host
                identity.default_master = host
                identity.save()
                LOG.info(f"identity saved: {identity.IDENTITY_FILE.path}")
                self.bus.emit(Message("hm.ggwave.identity_updated"))
                self.stop()
