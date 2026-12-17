import json
import socket
import threading
import time
from pathlib import Path

import uvicorn
import webview

from app.main import app

HOST = "127.0.0.1"
CONFIG_FILE = Path.home() / ".videodownapp.json"


class Api:
    """Exposed to the page as window.pywebview.api."""

    def get_save_dir(self):
        try:
            return json.loads(CONFIG_FILE.read_text(encoding="utf-8")).get("save_dir")
        except (OSError, ValueError):
            return None

    def choose_save_dir(self):
        start = self.get_save_dir() or str(Path.home() / "Downloads")
        result = window.create_file_dialog(webview.FOLDER_DIALOG, directory=start)
        if not result:
            return self.get_save_dir()
        folder = result[0] if isinstance(result, (list, tuple)) else result
        CONFIG_FILE.write_text(json.dumps({"save_dir": folder}), encoding="utf-8")
        return folder

    def default_dir(self):
        return str(Path.home() / "Downloads")



def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind((HOST, 0))
        return sock.getsockname()[1]


def run_server(port: int):
    uvicorn.run(app, host=HOST, port=port, log_level="warning")


def main():
    port = find_free_port()
    server_thread = threading.Thread(target=run_server, args=(port,), daemon=True)
    server_thread.start()
    time.sleep(1)

    global window
    window = webview.create_window(
        "Video Downloader",
        f"http://{HOST}:{port}/ui",
        width=560,
        height=420,
        resizable=True,
        js_api=Api(),
    )
    webview.start()


if __name__ == "__main__":
    main()
