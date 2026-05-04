import sys
import os
from pathlib import Path

import webview
from bridge import EditorBridge

def main():
    backend = "cef"
    for arg in sys.argv[1:]:
        if arg.startswith("--backend="):
            backend = arg.split("=", 1)[1]

    print(f"Starting PortoWrite spike (backend: {backend})")

    html_path = Path(__file__).parent / "editor" / "index.html"
    bridge = EditorBridge()

    webview.create_window(
        title="PortoWrite Spike",
        url=str(html_path),
        js_api=bridge,
        width=1100,
        height=800
    )
    webview.start(gui=backend, debug=True)

if __name__ == "__main__":
    main()
