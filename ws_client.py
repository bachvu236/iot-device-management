import json
import threading
from typing import Callable, Optional

from websocket import WebSocketApp


class WebSocketManager:
    def __init__(
        self,
        logger,
        on_message: Optional[Callable[[str], None]] = None,
        on_status_change: Optional[Callable[[bool], None]] = None,
    ) -> None:
        self.logger = logger
        self.on_message = on_message
        self.on_status_change = on_status_change
        self.ws_app = None
        self.ws_thread = None
        self.connected = False
        self.handshake_payload: Optional[dict] = None
        self._handshake_lock = threading.Lock()
        # When True, send handshake automatically on connect if handshake_payload is set
        self.auto_handshake: bool = False

    def connect(self, ws_url: str) -> None:
        if self.connected:
            self.logger.log("WebSocket is already connected.")
            return

        if not ws_url:
            self.logger.log("WebSocket URL is empty.")
            return

        self.logger.log(f"Connecting to WebSocket: {ws_url}")

        def run_ws() -> None:
            self.ws_app = WebSocketApp(
                ws_url,
                on_open=self._on_open,
                on_message=self._on_message,
                on_error=self._on_error,
                on_close=self._on_close,
            )
            try:
                self.ws_app.run_forever()
            except Exception as exc:
                self.logger.log(f"WebSocket run_forever exception: {exc}")

        self.ws_thread = threading.Thread(target=run_ws, daemon=True)
        self.ws_thread.start()

    def disconnect(self) -> None:
        if self.ws_app is None:
            self.logger.log("No active WebSocket connection.")
            return

        self.logger.log("Disconnecting WebSocket...")
        try:
            self.ws_app.close()
        except Exception as exc:
            self.logger.log(f"Disconnect error: {exc}")

    def send_json(self, payload: dict) -> None:
        if not self.connected or self.ws_app is None:
            self.logger.log("Cannot send via WebSocket: not connected.")
            return

        try:
            raw_payload = json.dumps(payload)
            self.ws_app.send(raw_payload)
            self.logger.log(f"Sent WebSocket message: {raw_payload}")
        except Exception as exc:
            self.logger.log(f"WebSocket send error: {exc}")

    def set_handshake_payload(self, payload: dict) -> None:
        """Store handshake payload for later sending.

        Thread-safe setter used by UI code.
        """
        if not isinstance(payload, dict):
            self.logger.log("Handshake payload must be a JSON object/dict.")
            return
        with self._handshake_lock:
            self.handshake_payload = payload
        self.logger.log("Handshake payload set.")

    def send_handshake(self) -> None:
        """Validate and send the stored handshake payload via WebSocket."""
        with self._handshake_lock:
            payload = self.handshake_payload

        if payload is None:
            self.logger.log("No handshake payload set; skipping send.")
            return

        # Simple validation: must be a dict and have action == 'handshake' or at least an 'action' key
        if not isinstance(payload, dict):
            self.logger.log("Invalid handshake payload: must be a JSON object/dict.")
            return

        action = payload.get("action")
        if action != "handshake" and "action" not in payload:
            self.logger.log("Invalid handshake payload: missing required 'action' field (expected 'handshake').")
            return

        # Use existing send_json which logs on send
        try:
            self.send_json(payload)
            self.logger.log("Handshake sent successfully.")
        except Exception as exc:
            self.logger.log(f"Failed to send handshake: {exc}")

    def _set_connected(self, value: bool) -> None:
        self.connected = value
        if self.on_status_change:
            self.on_status_change(value)

    def _on_open(self, _ws) -> None:
        self._set_connected(True)
        self.logger.log("WebSocket connected.")
        # Automatically send handshake if enabled and payload is set
        try:
            if getattr(self, "auto_handshake", False) and self.handshake_payload is not None:
                # send in a separate thread to avoid blocking the on_open handler
                threading.Thread(target=self.send_handshake, daemon=True).start()
        except Exception:
            # ensure no exceptions propagate from handshake sending
            pass

    def _on_message(self, _ws, message: str) -> None:
        if self.on_message:
            self.on_message(message)
        else:
            self.logger.log(f"WebSocket received: {message}")

    def _on_error(self, _ws, error) -> None:
        self.logger.log(f"WebSocket error: {error}")

    def _on_close(self, _ws, close_status_code, close_msg) -> None:
        self._set_connected(False)
        self.logger.log(f"WebSocket closed. code={close_status_code}, message={close_msg}")
