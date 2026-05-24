# 🚀 Tkinter WebSocket + HTTP Client

A lightweight Python 3 desktop client built with `tkinter` for testing
and interacting with servers via **WebSocket** and **HTTP**.

This tool is designed for developers who need a simple UI to send
JSON-based commands, debug APIs, and monitor responses in real time.

------------------------------------------------------------------------

## ✨ Features

-   🧩 **User-friendly GUI (Tkinter)**
-   ⚡ **WebSocket support**
    -   Connect / Disconnect
    -   Send JSON messages
    -   Real-time response logging
-   🌐 **HTTP client**
    -   Send customizable HTTP requests (method, headers, body)
-   📋 **Command input**
    -   Paste or edit JSON commands easily
-   🎯 **Quick presets**
    -   5 selectable default commands for fast testing
-   🪵 **Live logging panel**
    -   Displays connection status, requests, responses, and errors
-   🧵 **Non-blocking UI**
    -   WebSocket and HTTP run in background threads
-   ✅ **JSON validation before sending**

------------------------------------------------------------------------

## 🗂 Project Structure

	tk_ws_http_client_refactored/
	├── main.py
	├── ui.py
	├── ws_client.py
	├── http_client.py
	├── utilities.py
	├── requirements.txt
	└── README.md

------------------------------------------------------------------------

## ⚙️ Requirements

-   Python **3.10+**
-   tkinter (included with Python, Linux may need python3-tk)

------------------------------------------------------------------------

## 📦 Installation

``` bash
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
```

------------------------------------------------------------------------

## ▶️ Run

``` bash
python main.py
```

------------------------------------------------------------------------

## 🧪 Usage

### WebSocket

-   Enter URL: ws://localhost:8765/ws
-   Click Connect → Send → Disconnect

Example:

``` json
{
  "action": "ping",
  "timestamp": "2026-03-27T12:00:00Z"
}
```

### HTTP

``` json
{
  "method": "POST",
  "path": "/api/commands",
  "headers": {"Content-Type": "application/json"},
  "body": {"action": "status"},
  "timeout": 10
}
```

------------------------------------------------------------------------

## 🛠 Tech Stack

-   Python
-   Tkinter
-   requests
-   websocket-client

------------------------------------------------------------------------

## 📄 License

Free to use and modify.

------------------------------------------------------------------------

## 🤝 Handshake (new)

- **Default command:** A new `Handshake` preset is available in the default commands list. It contains a sample payload:

```json
{
    "action": "handshake",
    "clientId": "replace-me",
    "capabilities": {}
}
```

- **Auto-send on connect:** In the Server configuration area there is an "Auto-send handshake on connect" checkbox. When enabled, if a handshake JSON payload is present in the request editor it will be sent automatically once the WebSocket connection opens.

- **Manual send:** You can still edit the handshake JSON in the request area and press Send to transmit the handshake manually; the UI will log the send and any server response.

- **Validation:** The client performs simple validation and will not send non-JSON or payloads missing the `action` field; errors appear in the UI log.
