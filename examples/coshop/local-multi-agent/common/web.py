# ASHA 0.5.i.coshop.0.1 · common/web.py — one local service per unit (INV-12, INV-15, guardian INV-01)
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""A small HTTP service that binds 127.0.0.1 only and checks, in this order:
Host (421) → Origin (403) → method and route (405/404) → size (411/413) →
signature (401) → guardian decision token (403).

Three kinds of route:
  signed (default) — Ed25519 from a registered unit AND a guardian decision token,
                     unless the route is listed in no_decision (control plane: /append, /heartbeat, /decide)
  page             — only from the coshop page: the Origin header must equal page_origin
                     (the route itself then checks a launch-code session)
  public           — GET /health only
Absent settings mean the secure value: no page_origin means page routes and every Origin are refused.
"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import decision
from .signing import KeyRing, sha256_hex

BIND = "127.0.0.1"
DEFAULT_MAX_BODY = 64 * 1024

SECURITY_HEADERS = {
    "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Cache-Control": "no-store",
}


class Request:
    def __init__(self, method, path, sender, body_bytes, body, kind, decision_claims=None):
        self.method, self.path, self.sender = method, path, sender
        self.body_bytes, self.body, self.kind = body_bytes, body, kind
        self.decision = decision_claims


class Service:
    def __init__(self, name, port, keyring: KeyRing, routes, public=(), page=(), no_decision=(),
                 page_origin=None, max_body=DEFAULT_MAX_BODY, on_deny=None):
        self.name, self.keyring, self.routes = name, keyring, dict(routes)
        self.public, self.page, self.no_decision = set(public), set(page), set(no_decision)
        self.page_origin = page_origin
        self.max_body = max_body
        self.on_deny = on_deny or (lambda code, route, sender: None)
        self.nonces = decision.NonceCache()
        self.httpd = ThreadingHTTPServer((BIND, port), self._handler())
        self.httpd.daemon_threads = True
        self.port = self.httpd.server_address[1]

    def allowed_hosts(self):
        p = self.port
        return {f"127.0.0.1:{p}", f"localhost:{p}", f"[::1]:{p}"}

    def _handler(self):
        svc = self

        class H(BaseHTTPRequestHandler):
            server_version = "coshop"
            sys_version = ""

            def log_message(self, *a):  # no request lines on stderr
                return

            def _send(self, status, obj):
                data = json.dumps(obj, separators=(",", ":")).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                for k, v in SECURITY_HEADERS.items():
                    self.send_header(k, v)
                if svc.page_origin and self.headers.get("Origin") == svc.page_origin:
                    self.send_header("Access-Control-Allow-Origin", svc.page_origin)
                    self.send_header("Vary", "Origin")
                self.end_headers()
                self.wfile.write(data)

            def _deny(self, status, code, sender=None):
                try:
                    svc.on_deny(code, self.path.split("?")[0], sender)
                finally:
                    self._send(status, {"error": code})

            def _go(self, method):
                path = self.path.split("?")[0]
                if self.headers.get("Host") not in svc.allowed_hosts():
                    return self._deny(421, "bad_host")
                key = (method, path)
                origin = self.headers.get("Origin")
                if key in svc.page:
                    if not svc.page_origin or origin != svc.page_origin:
                        return self._deny(403, "bad_origin")
                elif origin is not None and origin != svc.page_origin:
                    return self._deny(403, "bad_origin")
                if key not in svc.routes:
                    if any(p == path for (_, p) in svc.routes):
                        return self._deny(405, "method_not_allowed")
                    return self._deny(404, "no_route")
                body_bytes = b""
                if method == "POST":
                    n = self.headers.get("Content-Length")
                    if n is None:
                        return self._deny(411, "length_required")
                    try:
                        n = int(n)
                    except ValueError:
                        return self._deny(400, "bad_length")
                    if n < 0 or n > svc.max_body:
                        return self._deny(413, "too_large")
                    body_bytes = self.rfile.read(n)
                body = {}
                if body_bytes:
                    try:
                        body = json.loads(body_bytes)
                    except ValueError:
                        return self._deny(400, "bad_json")
                    if not isinstance(body, dict):
                        return self._deny(400, "bad_json")
                sender, claims, kind = None, None, "signed"
                if key in svc.public:
                    kind = "public"
                elif key in svc.page:
                    kind = "page"
                else:
                    ok, sender, code = svc.keyring.check(self.headers, path, body_bytes)
                    if not ok:
                        return self._deny(401, code, sender)
                    if key not in svc.no_decision:
                        res = body.get("source") if isinstance(body.get("source"), str) else ""
                        ok, code, claims = decision.check(
                            svc.keyring, svc.nonces, self.headers.get(decision.HEADER), svc.keyring.run_id,
                            sender, svc.name, path, sha256_hex(body_bytes), res)
                        if not ok:
                            return self._deny(403, code, sender)
                try:
                    status, obj = svc.routes[key](Request(method, path, sender, body_bytes, body, kind, claims))
                except Exception:  # fail closed, no stack traces to callers
                    return self._deny(500, "internal_error", sender)
                self._send(status, obj)

            def do_GET(self):
                self._go("GET")

            def do_POST(self):
                self._go("POST")

            def do_PUT(self):
                self._go("PUT")

            def do_DELETE(self):
                self._go("DELETE")

            def do_PATCH(self):
                self._go("PATCH")

            def do_OPTIONS(self):
                """CORS preflight: answered only for page routes, only for the page's own origin."""
                path = self.path.split("?")[0]
                if self.headers.get("Host") not in svc.allowed_hosts():
                    return self._deny(421, "bad_host")
                origin = self.headers.get("Origin")
                if ("POST", path) not in svc.page or not svc.page_origin or origin != svc.page_origin:
                    return self._deny(403, "bad_origin")
                if (self.headers.get("Access-Control-Request-Method") != "POST"
                        or (self.headers.get("Access-Control-Request-Headers") or "").lower().replace(" ", "") not in ("", "content-type")):
                    return self._deny(403, "bad_preflight")
                self.send_response(204)
                for k, v in SECURITY_HEADERS.items():
                    self.send_header(k, v)
                self.send_header("Access-Control-Allow-Origin", svc.page_origin)
                self.send_header("Access-Control-Allow-Methods", "POST")
                self.send_header("Access-Control-Allow-Headers", "Content-Type")
                self.send_header("Access-Control-Max-Age", "600")
                self.send_header("Vary", "Origin")
                self.send_header("Content-Length", "0")
                self.end_headers()

        return H

    def serve_forever(self):
        self.httpd.serve_forever()

    def shutdown(self):
        self.httpd.shutdown()
        self.httpd.server_close()
