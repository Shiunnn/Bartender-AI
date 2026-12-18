"""Double-click launcher. Reuse this app, never a different local service."""
import socket
import sys
import threading
import time
import webbrowser
from pathlib import Path

import httpx
import uvicorn

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.main import app


def bar_ready(url):
    try:
        with httpx.Client(timeout=1, trust_env=False) as client:
            info = client.get(url + "/openapi.json").json()
            return info["info"]["title"] == "Bartender AI" and "/api/capabilities" in info["paths"]
    except (httpx.HTTPError, ValueError, TypeError, KeyError):
        return False


def open_when_ready(url):
    for _ in range(50):
        if bar_ready(url):
            webbrowser.open(url)
            return
        time.sleep(.2)
    print("Open this URL in your browser:", url)


if __name__ == "__main__":
    for port in range(8765, 8775):
        url = f"http://127.0.0.1:{port}"
        with socket.socket() as probe:
            if probe.connect_ex(("127.0.0.1", port)) != 0:
                break
        if bar_ready(url):
            webbrowser.open(url)
            sys.exit(0)
    else:
        sys.exit("No available local port")
    print("Bartender AI   ", url, "   Keep this window open. Ctrl+C to stop.")
    threading.Thread(target=open_when_ready, args=(url,), daemon=True).start()
    uvicorn.run(app, host="127.0.0.1", port=port, access_log=False)
