import json
import time
from types import SimpleNamespace

import pytest

from ws_client import WebSocketManager


class DummyLogger:
    def __init__(self):
        self.entries = []

    def log(self, message: str) -> None:
        self.entries.append(message)


def test_send_handshake_valid_payload():
    logger = DummyLogger()
    mgr = WebSocketManager(logger=logger)

    payload = {"action": "handshake", "clientId": "abc123"}
    mgr.set_handshake_payload(payload)

    sent = []

    class WSAppStub:
        def send(self, raw):
            sent.append(raw)

    mgr.ws_app = WSAppStub()
    mgr.connected = True

    mgr.send_handshake()

    assert len(sent) == 1
    assert json.loads(sent[0]) == payload
    # expect a success log entry
    assert any("Handshake sent successfully" in e for e in logger.entries)


def test_send_handshake_invalid_payload():
    logger = DummyLogger()
    mgr = WebSocketManager(logger=logger)

    # invalid: not a dict
    mgr.set_handshake_payload("not-a-dict")

    sent = []

    class WSAppStub:
        def send(self, raw):
            sent.append(raw)

    mgr.ws_app = WSAppStub()
    mgr.connected = True

    mgr.send_handshake()

    assert len(sent) == 0
    assert any("Handshake payload must be a JSON object" in e or "Invalid handshake payload" in e for e in logger.entries)


def test_auto_handshake_on_open_triggers_send():
    logger = DummyLogger()
    mgr = WebSocketManager(logger=logger)

    payload = {"action": "handshake", "clientId": "open-trigger"}
    mgr.set_handshake_payload(payload)
    mgr.auto_handshake = True

    sent = []

    class WSAppStub:
        def send(self, raw):
            sent.append(raw)

    mgr.ws_app = WSAppStub()

    # Simulate on_open being called by the underlying library
    mgr._on_open(None)

    # send_handshake runs in a background thread; wait briefly
    timeout = time.time() + 1.0
    while time.time() < timeout and len(sent) == 0:
        time.sleep(0.01)

    assert len(sent) == 1
    assert json.loads(sent[0]) == payload
