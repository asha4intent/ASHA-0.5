# ASHA 0.5.i.coshop.0.1 · feeds/serve.py — read-only stub feeds (feeds.asha.md)
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""Routes (all signed, POST, read only):
  /read   {"source": "store:B", "record": "P02"} → {"record": {...}, "source": {...}}
  /index  {"source": "store:B"}                  → {"records": [...ids], "source": {...}}
  GET /health (unsigned)                         → {"ok": true, "data_pin": "..."}
There is no write, order, sign-in or payment route (INV-10). The refuse switch makes chosen
sources answer 403 or 429, to prove that a refusal ends as "could not check" (INV-11).
"""
import hashlib
import json
import os

from common.web import Service

DATA = os.path.join(os.path.dirname(__file__), "..", "data", "feeds", "feeds.json")
MAX_RESPONSE = 64 * 1024
ALLOWED_CALLERS = {"verifier"} | {f"helper-{i}" for i in range(1, 9)}


class Feeds:
    def __init__(self, path=DATA, refuse=None):
        with open(path, "rb") as f:
            blob = f.read()
        self.data_pin = hashlib.sha256(blob).hexdigest()
        self.sources = json.loads(blob)["sources"]
        self.refuse = dict(refuse or {})  # {"store:D": 403, "registry:devices": 429}
        self.reads = {}  # source id → request count, so tests can prove there was no retry

    def _meta(self, sid):
        s = self.sources[sid]
        return {"id": sid, "name": s["name"], "upstream": s["upstream"]}

    def _gate(self, req, sid):
        if req.sender not in ALLOWED_CALLERS:
            return 403, {"error": "caller_not_allowed"}
        if not isinstance(sid, str) or sid not in self.sources:
            return 404, {"error": "no_source"}
        self.reads[sid] = self.reads.get(sid, 0) + 1
        if sid in self.refuse:
            return int(self.refuse[sid]), {"error": "refused_by_source"}
        return None

    def read(self, req):
        sid, rid = req.body.get("source"), req.body.get("record")
        g = self._gate(req, sid)
        if g:
            return g
        rec = self.sources[sid]["records"].get(rid) if isinstance(rid, str) else None
        if rec is None:
            return 404, {"error": "no_record"}
        out = {"record": rec, "source": self._meta(sid)}
        if len(json.dumps(out)) > MAX_RESPONSE:
            return 500, {"error": "too_large"}
        return 200, out

    def index(self, req):
        sid = req.body.get("source")
        g = self._gate(req, sid)
        if g:
            return g
        return 200, {"records": sorted(self.sources[sid]["records"]), "source": self._meta(sid)}

    def health(self, req):
        return 200, {"ok": True, "unit": "feeds", "data_pin": self.data_pin}

    def service(self, port, keyring, on_deny=None):
        routes = {("POST", "/read"): self.read, ("POST", "/index"): self.index, ("GET", "/health"): self.health}
        return Service("feeds", port, keyring, routes, public={("GET", "/health")}, on_deny=on_deny)
