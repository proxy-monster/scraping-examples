"""A tiny local HTTP forward proxy for tests: no network, no proxy.monster account.

It accepts absolute-form requests (``GET http://site/path``), checks the
Basic ``Proxy-Authorization`` header and answers with JSON describing what
it received, so a test can assert which username, password (with its
country/session suffixes) and URL a client sent. A wrong password gets a
407, like the real gateway.
"""

import base64
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

EXPECTED_USER = "demo-user"
EXPECTED_PASS_PREFIX = "demo-pass"


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        auth = self.headers.get("Proxy-Authorization", "")
        user = password = None
        if auth.startswith("Basic "):
            user, _, password = base64.b64decode(auth[6:]).decode().partition(":")
        if user is None or not user.startswith(EXPECTED_USER) or not password.startswith(EXPECTED_PASS_PREFIX):
            self.send_response(407)
            self.send_header("Proxy-Authenticate", 'Basic realm="proxy.monster"')
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        body = json.dumps({"url": self.path, "user": user, "password": password}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class FakeProxy:
    """``with FakeProxy() as proxy:`` then point the client at ``proxy.port``."""

    def __enter__(self):
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *exc):
        self.server.shutdown()
        self.server.server_close()
