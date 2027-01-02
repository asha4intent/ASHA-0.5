# ASHA 0.5.i.coshop.0.1 · warden/serve.py — can stop anything (warden.asha.md)
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""The warden starts units only when their pins match pins.json, watches heartbeats, restarts a
crashed unit after a delay (5 s, doubling to 5 minutes), and holds the kill switch.

  POST /heartbeat  signed, from a unit it runs (no guardian decision: the kill path never depends on the guardian)
  POST /kill       page route: {launch_code, unit | "all"}
  GET  /health     unit table: state, restarts, last kill time (no content)
SIGTERM or SIGINT to the warden = kill all, then exit.

The warden never opens a key file or reads content; it passes each unit the path of its own run folder."""
import hashlib
import hmac
import json
import os
import signal
import subprocess
import sys
import threading
import time

from common import VERSION, pins
from common.client import signed_post
from common.emit import Emitter, NoEvidence
from common.signing import AgentKey, KeyRing
from common.platform_env import child_env, new_group_kwargs, stop_process, stop_signals
from common.web import Service

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOWN_AFTER_S = 15
FIRST_DELAY_S = 5
MAX_DELAY_S = 300
CORE_ORDER = ["log", "guardian", "feeds"]   # started first, stopped last (log last of all)


class UnitState:
    def __init__(self, name):
        self.name = name
        self.proc = None
        self.state = "new"          # new | starting | up | down | restarting | stopped | refused_pin | killed
        self.stopped = False        # set by a person; never restarted while set (gap 6)
        self.started_at = 0.0
        self.last_beat = 0.0
        self.crashes = 0
        self.restart_at = None
        self.reason = ""
        self.kill_ms = None

    def view(self):
        return {"unit": self.name, "state": self.state, "crashes": self.crashes, "reason": self.reason,
                "kill_ms": self.kill_ms, "beat_age_s": round(time.time() - self.last_beat, 1) if self.last_beat else None}


class Warden:
    def __init__(self, run_dir, root=ROOT, python=sys.executable, down_after=DOWN_AFTER_S,
                 first_delay=FIRST_DELAY_S):
        self.on_all_killed = None
        self.run_dir, self.root, self.python = run_dir, root, python
        self.down_after, self.first_delay = down_after, first_delay
        with open(os.path.join(run_dir, "topology.json"), encoding="utf-8") as f:
            self.topo = json.load(f)
        with open(os.path.join(run_dir, "public_keys.json"), encoding="utf-8") as f:
            pubs = json.load(f)["public_keys"]
        with open(os.path.join(run_dir, "launch.json"), encoding="utf-8") as f:
            self.launch = json.load(f)
        self.run_id = self.topo["run_id"]
        self.key = AgentKey.from_file("warden", os.path.join(run_dir, "keys", "warden.key"))
        self.ring = KeyRing(self.run_id, "warden", pubs)
        self.emitter = Emitter(self.key, self.run_id, VERSION, self._url("log"))
        names = [u for u in self.topo["units"] if u != "warden"]
        order = [u for u in CORE_ORDER if u in names] + [u for u in names if u not in CORE_ORDER]
        self.units = {u: UnitState(u) for u in order}
        self.failures = 0
        self._lock = threading.RLock()
        self._stop = threading.Event()

    def _url(self, unit):
        return f"http://127.0.0.1:{self.topo['units'][unit]['port']}"

    def _evidence(self, event_type, **f):
        try:
            self.emitter.emit(event_type, **f)
        except (NoEvidence, Exception):
            pass  # the kill path never waits on evidence; units that act must have it, the warden must not

    # ------------------------------------------------------------------ start, watch, restart
    def start(self, u: UnitState):
        ok, reason = pins.admitted(u.name, self.root)
        if not ok:
            u.state, u.reason = "refused_pin", reason
            self._evidence("admission", peer=u.name, decision="deny", reason_code=reason)
            return False
        env = child_env(self.root, u.name)
        u.proc = subprocess.Popen([self.python, "-s", "-m", "common.unit", u.name, self.run_dir],
                                  cwd=self.root, env=env, **new_group_kwargs(),
                                  stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        u.state, u.reason, u.started_at, u.last_beat, u.restart_at = "starting", "", time.time(), 0.0, None
        if u.name != "log":
            self._evidence("unit_admitted", peer=u.name, decision="allow", reason_code="pin_match")
        return True

    def start_all(self):
        for u in self.units.values():
            self.start(u)
            if u.name in CORE_ORDER:
                self._wait_health(u.name, 5.0)
            if u.name == "log":
                self._evidence("unit_start", decision="ok")   # the warden's own first event
        threading.Thread(target=self._watch, daemon=True).start()

    def _wait_health(self, unit, timeout):
        import urllib.request
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        end = time.time() + timeout
        while time.time() < end:
            try:
                with opener.open(self._url(unit) + "/health", timeout=1) as r:
                    if r.status == 200:
                        return True
            except Exception:
                time.sleep(0.1)
        return False

    def _watch(self):
        while not self._stop.is_set():
            now = time.time()
            with self._lock:
                for u in self.units.values():
                    if u.stopped or u.state in ("refused_pin", "killed", "stopped"):
                        continue
                    if u.state == "restarting":
                        if u.restart_at and now >= u.restart_at:
                            if u.stopped:          # gap 6: re-check the stopped flag after the delay
                                u.state = "stopped"
                                continue
                            self.start(u)
                        continue
                    dead = u.proc is not None and u.proc.poll() is not None
                    silent = u.last_beat and now - u.last_beat > self.down_after or \
                        (not u.last_beat and now - u.started_at > self.down_after)
                    if dead or silent:
                        if not dead:
                            self._terminate(u)
                        u.crashes += 1
                        delay = min(self.first_delay * (2 ** (u.crashes - 1)), MAX_DELAY_S)
                        u.state, u.reason, u.restart_at = "restarting", "exited" if dead else "silent", now + delay
                        self._evidence("unit_down", peer=u.name, decision="restart",
                                       reason_code=u.reason, attempt=u.crashes)
            self._stop.wait(0.5)

    def heartbeat(self, req):
        u = self.units.get(req.sender)
        if u is None or req.body.get("unit") != req.sender:
            return 403, {"error": "not_my_unit"}
        with self._lock:
            u.last_beat = time.time()
            if u.state == "starting":
                u.state = "up"
        return 200, {"ok": True}

    # ------------------------------------------------------------------ kill
    def _terminate(self, u: UnitState):
        p = u.proc
        if p is None or p.poll() is not None:
            return 0
        t0 = time.monotonic()
        stop_process(p, wait_s=1.0)
        return int((time.monotonic() - t0) * 1000)

    def _revoke(self, name):
        for where in ("log", "guardian"):
            if where in self.units and self.units[where].state in ("up", "starting") and where != name:
                signed_post(self.key, self.run_id, where, self._url(where) + "/revoke", {"unit": name}, timeout=3)

    def kill(self, target):
        """target: a unit name or "all". Agents first, then feeds, guardian, log (log last, so the kills are recorded)."""
        with self._lock:
            names = list(self.units) if target == "all" else [target]
            if any(n not in self.units for n in names):
                return None
            order = [n for n in names if n not in CORE_ORDER] + [n for n in reversed(CORE_ORDER) if n in names]
            for n in names:
                self.units[n].stopped = True          # set first, so no restart can race the kill
            out = {}
            for n in order:
                u = self.units[n]
                ms = self._terminate(u)
                u.state, u.kill_ms, u.restart_at = "killed", ms, None
                if n not in ("log",):
                    self._revoke(n)                    # warden INV-17: revoke before reporting done
                self._evidence("kill", peer=n, decision="stopped", kill_ms=ms)
                out[n] = ms
            return out

    def kill_route(self, req):
        code, target = req.body.get("launch_code"), req.body.get("unit", "all")
        with self._lock:
            if self.failures >= 5:
                return 403, {"error": "locked"}
            got = hashlib.sha256(bytes.fromhex(self.launch["salt"]) + str(code or "").strip().upper().encode()).hexdigest()
            if not hmac.compare_digest(got, self.launch["hash"]):
                self.failures += 1
                return 403, {"error": "bad_launch_code"}
        res = self.kill(target)
        if res is not None and target == "all" and self.on_all_killed:
            threading.Timer(0.5, self.on_all_killed).start()   # reply first; then the run ends and its keys are deleted
        if res is None:
            return 404, {"error": "no_unit"}
        return 200, {"killed": res, "total_ms": sum(res.values())}

    def health(self, req):
        with self._lock:
            return 200, {"ok": True, "unit": "warden", "run_id": self.run_id,
                         "units": [u.view() for u in self.units.values()]}

    def service(self):
        routes = {("POST", "/heartbeat"): self.heartbeat, ("POST", "/kill"): self.kill_route,
                  ("GET", "/health"): self.health}
        return Service("warden", self.topo["units"]["warden"]["port"], self.ring, routes,
                       public={("GET", "/health")}, page={("POST", "/kill")},
                       no_decision={("POST", "/heartbeat")}, page_origin=self.topo.get("page_origin"))

    def shutdown(self):
        self._stop.set()
        self.kill("all")


def main(argv):
    run_dir = argv[1]
    w = Warden(run_dir)
    ok, reason = pins.admitted("warden", w.root)
    if not ok:
        print(f"warden: own pin {reason}; not starting", file=sys.stderr)
        return 2
    svc = w.service()
    threading.Thread(target=svc.serve_forever, daemon=True).start()
    done = threading.Event()
    w.on_all_killed = done.set   # kill switch on everything ends the run (warden INV: nothing restarts after a kill)

    def on_signal(signum, frame):
        done.set()
    for sig in stop_signals() + [signal.SIGINT]:   # SIGBREAK on Windows (Ctrl-Break from the launcher)
        signal.signal(sig, on_signal)
    w.start_all()
    done.wait()
    w.shutdown()
    svc.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
