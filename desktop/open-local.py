"""Portable offline-web launcher for machines with Python 3."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import webbrowser

handler = partial(SimpleHTTPRequestHandler, directory=str(Path(__file__).resolve().parent / "web"))
try:
    server = ThreadingHTTPServer(("127.0.0.1", 41953), handler)
except OSError:
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
with server:
    url = f"http://127.0.0.1:{server.server_port}/"
    print(url, flush=True)
    webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
