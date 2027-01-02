# ASHA 0.5.i.coshop.0.1 · page/serve.py — serves the dashboard page on 127.0.0.1 (only with `coshop up --page`)
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""GET / or /coshop.html → page/coshop.html (read once at start)   GET /topology.json → the five ports the page calls.
Nothing else: no directory listing, no other files, no POST. Host must be 127.0.0.1:<port>."""
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PAGE_UNITS = ("planner", "verifier", "guardian", "warden", "log")
HEADERS = {"X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer", "X-Frame-Options": "DENY",
           "Cross-Origin-Opener-Policy": "same-origin", "Cache-Control": "no-store"}


def start(port, topo, root):
    with open(os.path.join(root, "page", "coshop.html"), "rb") as f:
        page = f.read()
    with open(os.path.join(root, "policy", "guardian.json"), encoding="utf-8") as f:
        egress = json.load(f).get("egress", {}).get("fetcher", [])
    topo_json = json.dumps({"ports": {u: topo["units"][u]["port"] for u in PAGE_UNITS},
                            "real_data": bool(topo.get("real_data")), "standin": bool(topo.get("fetch_standin")),
                            "egress": egress if topo.get("real_data") else []}).encode()
    host = f"127.0.0.1:{port}"

    class H(BaseHTTPRequestHandler):
        server_version = "coshop"
        sys_version = ""

        def log_message(self, *a):
            return

        def _send(self, status, body, ctype):
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            for k, v in HEADERS.items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.headers.get("Host") != host:
                return self._send(421, b"bad host", "text/plain")
            path = self.path.split("?")[0]
            if path in ("/", "/coshop.html"):
                return self._send(200, page, "text/html; charset=utf-8")
            if path == "/topology.json":
                return self._send(200, topo_json, "application/json")
            return self._send(404, b"not found", "text/plain")

        def do_POST(self):
            self._send(405, b"read only", "text/plain")
        do_PUT = do_DELETE = do_PATCH = do_OPTIONS = do_POST

    httpd = ThreadingHTTPServer(("127.0.0.1", port), H)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd
