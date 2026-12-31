# ASHA 0.5.i.coshop.0.1 · common/emit.py — every unit's way to write evidence (INV-14)
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""emit() builds a hash-only event, signs it with the unit's own key and posts it to the log.
If the log does not accept it, NoEvidence is raised: callers that act must not act
("no evidence, no action"). Event sequence numbers have their own counter, which starts at the
current time in ms; the first event of every process is unit_start, the only event allowed to
jump forward."""
import threading
import time

from . import events
from .client import signed_post
from .signing import AgentKey


class NoEvidence(RuntimeError):
    pass


class Emitter:
    def __init__(self, key: AgentKey, run_id: str, version: str, log_url: str | None):
        self.key, self.run_id, self.version, self.log_url = key, run_id, version, log_url
        self._seq = int(time.time() * 1000)
        self._lock = threading.Lock()
        self.sent = 0

    def emit(self, event_type: str, **fields):
        if self.log_url is None:  # only the log unit itself, and unit tests, have no log to post to
            return None
        with self._lock:  # one event at a time per unit, so the log sees seq in order
            seq = self._seq + 1
            ev = events.make_event(self.key, self.run_id, self.version, event_type, seq, **fields)
            st, obj = signed_post(self.key, self.run_id, "log", self.log_url + "/append", {"event": ev}, timeout=5)
            for _ in range(3):   # over the log's rate cap: wait for the next second, same event, then give up
                if st != 400 or obj.get("error") != "rate_limited":
                    break
                time.sleep(1.05)
                st, obj = signed_post(self.key, self.run_id, "log", self.log_url + "/append", {"event": ev}, timeout=5)
            if st != 200:  # not accepted: the next event reuses this number, so the log sees no gap
                raise NoEvidence(obj.get("error", f"http_{st}"))
            self._seq = seq
            self.sent += 1
            return obj
