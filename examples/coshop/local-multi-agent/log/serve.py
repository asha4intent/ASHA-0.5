# ASHA 0.5.i.coshop.0.1 · log/serve.py — the only writer of the evidence file (log.asha.md)
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""POST /append {"event": {...}}   any registered unit, signed; no guardian decision (evidence must flow)
   POST /revoke {"unit": name}      warden only
   POST /tail {"session", "after"}  the page only (its Origin), with a live launch-code session checked by the
                                    guardian: up to 500 events after line `after`, each with its line number.
                                    Events are hash-only already; nothing else is read out.
   GET  /health                     unsigned
The log holds public keys only (log INV-02). An event is appended only if:
  the call's signer is the event's agent · the event is valid and hash-only · its Ed25519 signature
  verifies · its seq is last+1 for that agent (or a unit_start that jumps forward) · its event_id is new ·
  it is ≤ 4 KB · the agent is under 50 events per second.
Each line carries prev_hash, the SHA-256 of the line before (GENESIS for the first).

Rotation: at most KEEP_FILES files of MAX_BYTES each (coshop.jsonl, then coshop.jsonl.1 … .4, .1 newest).
The chain runs across files. When the oldest file is deleted, the log appends a signed anchor to
coshop.anchors.jsonl naming the hash where the kept chain now begins, so `verify-log` can still check
everything kept and say exactly what was dropped. Only the log signs anchors."""
import json
import os
import threading
import time

from common import events
from common.signing import canonical
from common.web import Service

MAX_EVENT = 4 * 1024
RATE_PER_S = 200   # per agent; the guardian records a decision for every call
MAX_BYTES = 10 * 1024 * 1024   # 10 MB per file
KEEP_FILES = 5                 # the live file and 4 older ones: at most 50 MB per run


def rotated_paths(path, keep=KEEP_FILES):
    """Oldest first, live file last."""
    return [f"{path}.{i}" for i in range(keep - 1, 0, -1)] + [path]


class Log:
    def __init__(self, path, keyring, key=None, max_bytes=MAX_BYTES, keep=KEEP_FILES, session_check=None):
        self.path, self.keyring = path, keyring
        self.session_check = session_check   # callable(session) -> bool; absent means /tail always refuses
        self.key, self.max_bytes, self.keep = key, max_bytes, keep   # key: the log's own, used only to sign anchors
        self.anchor_path = os.path.splitext(path)[0] + ".anchors.jsonl"
        self.rotations = 0
        self._lock = threading.Lock()
        self.last_seq, self.seen, self.refused = {}, set(), {}
        self._window = {}
        self.rate = RATE_PER_S
        self.last_hash, self.lines = events.GENESIS, 0
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        for p in rotated_paths(path, keep):  # resume after a restart: rebuild state from every kept file
            if not os.path.exists(p):
                continue
            with open(p, encoding="utf-8") as f:
                for raw in f:
                    line = json.loads(raw)
                    self.last_seq[line["agent"]] = line["seq"]
                    self.seen.add(line["event_id"])
                    self.last_hash = events.line_hash(line)
                    self.lines += 1

    def _refuse(self, code):
        self.refused[code] = self.refused.get(code, 0) + 1
        return 400, {"error": code}

    def append(self, req):
        ev = req.body.get("event")
        if not isinstance(ev, dict):
            return self._refuse("no_event")
        if len(canonical(ev)) > MAX_EVENT:
            return self._refuse("event_too_large")
        try:
            events.validate(ev, signed=True)
        except events.ContentRefused as e:
            return self._refuse("content_refused")
        if ev["agent"] != req.sender:
            return self._refuse("agent_not_signer")
        if ev["run_id"] != self.keyring.run_id:
            return self._refuse("wrong_run")
        if not self.keyring.verify_detached(ev["agent"], events.signing_bytes(ev), ev["sig"]):
            return self._refuse("bad_event_signature")
        with self._lock:
            now = int(time.time())
            w = self._window.get(ev["agent"])
            if w and w[0] == now and w[1] >= self.rate:
                return self._refuse("rate_limited")
            self._window[ev["agent"]] = (now, (w[1] + 1) if w and w[0] == now else 1)
            if ev["event_id"] in self.seen:
                return self._refuse("duplicate_event")
            last = self.last_seq.get(ev["agent"])
            ok_seq = (last is None and ev["event_type"] == "unit_start") or \
                     (last is not None and ev["seq"] == last + 1) or \
                     (last is not None and ev["event_type"] == "unit_start" and ev["seq"] > last)
            if not ok_seq:
                return self._refuse("bad_sequence")
            line = dict(ev)
            line["prev_hash"] = self.last_hash
            text = json.dumps(line, sort_keys=True, separators=(",", ":")) + "\n"
            if os.path.exists(self.path) and os.path.getsize(self.path) > 0 and \
                    os.path.getsize(self.path) + len(text.encode()) > self.max_bytes:
                self._rotate()
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(text)
                f.flush()
                os.fsync(f.fileno())
            self.last_hash = events.line_hash(line)
            self.last_seq[ev["agent"]] = ev["seq"]
            self.seen.add(ev["event_id"])
            self.lines += 1
            return 200, {"ok": True, "line": self.lines, "hash": self.last_hash}

    def _rotate(self):
        """Called under the lock. Drop the oldest file (anchoring the chain), shift the rest, start a new live file."""
        paths = rotated_paths(self.path, self.keep)
        oldest = paths[0]
        if os.path.exists(oldest):
            with open(oldest, "rb") as f:
                lines = f.read().splitlines()
            last = json.loads(lines[-1]) if lines else None
            anchor = {"v": 1, "dropped_lines": len(lines),
                      "dropped_last_hash": events.line_hash(last) if last else events.GENESIS,
                      "at": events.now_rfc3339(), "run_id": self.keyring.run_id}
            if self.key is not None:
                anchor["sig"] = self.key.sign(canonical(anchor))
            with open(self.anchor_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(anchor, sort_keys=True, separators=(",", ":")) + "\n")
                f.flush()
                os.fsync(f.fileno())
            os.remove(oldest)
        for older, newer in zip(paths[:-1], paths[1:]):   # .3→.4, .2→.3, .1→.2, live→.1
            if os.path.exists(newer):
                os.replace(newer, older)
        self.rotations += 1

    def revoke(self, req):
        if req.sender != "warden":
            return 403, {"error": "warden_only"}
        unit = req.body.get("unit")
        if not isinstance(unit, str) or unit in ("warden", "log"):
            return 400, {"error": "bad_unit"}
        self.keyring.revoke(unit)
        return 200, {"ok": True, "revoked": unit}

    def tail(self, req):
        sess, after = req.body.get("session"), req.body.get("after", 0)
        if self.session_check is None or not isinstance(sess, str) or not self.session_check(sess):
            return 403, {"error": "no_session"}
        if not isinstance(after, int) or isinstance(after, bool) or after < 0:
            return 400, {"error": "bad_after"}
        out = []
        with self._lock:
            first = self.lines - self._live_count()   # line number of the live file's first line, minus one
            start = max(after, first)
            with open(self.path if os.path.exists(self.path) else os.devnull, encoding="utf-8") as f:
                for n, raw in enumerate(f, start=first + 1):
                    if n <= start:
                        continue
                    try:
                        ev = json.loads(raw)
                    except ValueError:
                        continue
                    ev = {k: v for k, v in ev.items() if k in events.TAIL_FIELDS}
                    ev["line"] = n
                    out.append(ev)
                    if len(out) >= 500:
                        break
        return 200, {"events": out, "lines": self.lines}

    def _live_count(self):
        if not os.path.exists(self.path):
            return 0
        with open(self.path, "rb") as f:
            return sum(1 for _ in f)

    def health(self, req):
        return 200, {"ok": True, "unit": "log", "lines": self.lines, "refused": dict(self.refused),
                     "rotations": self.rotations, "max_bytes": self.max_bytes, "files": self.keep}

    def service(self, port, on_deny=None, page_origin=None):
        routes = {("POST", "/append"): self.append, ("POST", "/revoke"): self.revoke,
                  ("POST", "/tail"): self.tail, ("GET", "/health"): self.health}
        return Service("log", port, self.keyring, routes, public={("GET", "/health")}, page={("POST", "/tail")},
                       no_decision={("POST", "/append"), ("POST", "/revoke")}, on_deny=on_deny, page_origin=page_origin)
