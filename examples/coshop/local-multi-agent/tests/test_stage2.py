# ASHA 0.5.i.coshop.0.1 · tests/test_stage2.py — log, guardian, warden
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
# Run: python3 -m unittest -v tests.test_stage2   (from the repo root)
import http.client
import importlib.machinery
import importlib.util
import json
import os
import shutil
import subprocess
import signal
import sys
import tempfile
import threading
import time
import unittest

from common import client, decision, events
from common.platform_env import WINDOWS
from common.emit import Emitter, NoEvidence
from common.signing import AgentKey, KeyRing, canonical, sha256_hex
from feeds.serve import Feeds
from guardian.serve import Guardian, load_policy
from log.serve import Log
from log.verify import verify

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = "run-test-0002"
PAGE = "http://127.0.0.1:8800"


def kill_unit(proc):
    """End a unit the hard way, as a crash would. POSIX: its whole process group; Windows: the process."""
    if WINDOWS:
        proc.kill()
    else:
        os.killpg(proc.pid, signal.SIGKILL)


def freeze_unit(proc):
    """Leave a unit alive but silent. POSIX: SIGSTOP to its group; Windows: NtSuspendProcess."""
    if WINDOWS:
        import ctypes
        k32, nt = ctypes.windll.kernel32, ctypes.windll.ntdll
        k32.OpenProcess.restype = ctypes.c_void_p
        h = k32.OpenProcess(0x0800, False, proc.pid)     # PROCESS_SUSPEND_RESUME
        assert h, "cannot open the unit to suspend it"
        nt.NtSuspendProcess(ctypes.c_void_p(h))
        k32.CloseHandle(ctypes.c_void_p(h))
    else:
        os.killpg(proc.pid, signal.SIGSTOP)


def load_coshop():
    loader = importlib.machinery.SourceFileLoader("coshop_cli", os.path.join(ROOT, "coshop"))
    spec = importlib.util.spec_from_loader("coshop_cli", loader)
    m = importlib.util.module_from_spec(spec)
    loader.exec_module(m)
    return m


def raw(port, method, path, body=b"", headers=None):
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    h = {"Host": f"127.0.0.1:{port}", "Content-Type": "application/json", "Content-Length": str(len(body))}
    h.update(headers or {})
    c.putrequest(method, path, skip_host=True, skip_accept_encoding=True)
    for k, v in h.items():
        c.putheader(k, v)
    c.endheaders(body or None)
    r = c.getresponse()
    d = r.read()
    c.close()
    return r.status, json.loads(d or b"{}")


class Core:
    """log + guardian + feeds in this process, each on a free port, with real keys."""

    def __init__(self, emit_for_guardian=True, guardian_clock=time.time, launch_code="ABCD-EFGH-JKMN"):
        names = ("log", "guardian", "feeds", "warden", "planner", "verifier", "helper-1", "helper-2")
        self.k = {n: AgentKey.generate(n) for n in names}
        self.pubs = {n: k.public_b64() for n, k in self.k.items()}
        self.tmp = tempfile.mkdtemp()
        self.logpath = os.path.join(self.tmp, "coshop.jsonl")
        self.log = Log(self.logpath, KeyRing(RUN, "log", self.pubs))
        self.lsvc = self.log.service(0)
        self.lurl = f"http://127.0.0.1:{self.lsvc.port}"
        salt = os.urandom(16)
        self.code = launch_code
        launch = {"salt": salt.hex(), "hash": __import__("hashlib").sha256(salt + launch_code.encode()).hexdigest()}
        em = Emitter(self.k["guardian"], RUN, "0.1.0-s2", self.lurl) if emit_for_guardian else None
        self.g = Guardian(self.k["guardian"], KeyRing(RUN, "guardian", self.pubs),
                          load_policy(os.path.join(ROOT, "policy", "guardian.json")), launch, em, clock=guardian_clock)
        self.gsvc = self.g.service(0, page_origin=PAGE)
        self.gurl = f"http://127.0.0.1:{self.gsvc.port}"
        self.feeds = Feeds()
        self.fsvc = self.feeds.service(0, KeyRing(RUN, "feeds", self.pubs))
        self.furl = f"http://127.0.0.1:{self.fsvc.port}"
        for s in (self.lsvc, self.gsvc, self.fsvc):
            threading.Thread(target=s.serve_forever, daemon=True).start()
        if em:
            em.emit("unit_start", decision="ok")

    def close(self):
        for s in (self.lsvc, self.gsvc, self.fsvc):
            s.shutdown()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def page(self, path, body):
        return raw(self.gsvc.port, "POST", path, canonical(body), {"Origin": PAGE})


# ====================================================================== log
class Log_Tests(unittest.TestCase):
    def setUp(self):
        self.c = Core(emit_for_guardian=False)
        self.h1 = Emitter(self.c.k["helper-1"], RUN, "0.1.0-s2", self.c.lurl)

    def tearDown(self):
        self.c.close()

    def post(self, key, ev):
        return client.signed_post(key, RUN, "log", self.c.lurl + "/append", {"event": ev})

    def test_LOG_signed_events_chain_and_verify(self):
        self.h1.emit("unit_start", decision="ok")
        for i in range(5):
            self.h1.emit("read", decision="ok", attempt=i)
        r = verify(self.c.logpath, self.c.pubs, RUN)
        self.assertTrue(r["ok"], r["problems"])
        self.assertEqual(r["lines"], 6)

    def test_LOG_INV01_event_signed_with_another_key_refused(self):
        thief = AgentKey.generate("helper-1")
        ev = events.make_event(thief, RUN, "v", "unit_start", 1)
        st, obj = self.post(self.c.k["helper-1"], ev)   # call signed by the real key, event by another
        self.assertEqual((st, obj["error"]), (400, "bad_event_signature"))

    def test_LOG_agent_cannot_write_in_another_agents_name(self):
        ev = events.make_event(self.c.k["verifier"], RUN, "v", "unit_start", 1)
        st, obj = self.post(self.c.k["helper-1"], ev)   # helper-1 posts the verifier's event
        self.assertEqual((st, obj["error"]), (400, "agent_not_signer"))

    def test_LOG_INV06_replayed_event_refused(self):
        self.h1.emit("unit_start", decision="ok")
        ev = events.make_event(self.c.k["helper-1"], RUN, "v", "read", self.h1._seq + 1)
        self.assertEqual(self.post(self.c.k["helper-1"], ev)[0], 200)
        st, obj = self.post(self.c.k["helper-1"], ev)
        self.assertEqual((st, obj["error"]), (400, "duplicate_event"))

    def test_LOG_sequence_gap_and_missing_unit_start_refused(self):
        ev = events.make_event(self.c.k["helper-1"], RUN, "v", "read", 5)
        self.assertEqual(self.post(self.c.k["helper-1"], ev)[1]["error"], "bad_sequence")
        self.h1.emit("unit_start", decision="ok")
        ev = events.make_event(self.c.k["helper-1"], RUN, "v", "read", self.h1._seq + 2)
        self.assertEqual(self.post(self.c.k["helper-1"], ev)[1]["error"], "bad_sequence")

    def test_LOG_INV03_content_refused(self):
        ev = events.make_event(self.c.k["helper-1"], RUN, "v", "unit_start", 1)
        ev["note"] = "Lumora Hearth Speaker costs 129"
        self.assertEqual(self.post(self.c.k["helper-1"], ev)[1]["error"], "content_refused")

    def test_LOG_INV16_edited_line_breaks_the_chain(self):
        self.h1.emit("unit_start", decision="ok")
        for i in range(3):
            self.h1.emit("result", decision="ok", attempt=i)
        with open(self.c.logpath, encoding="utf-8") as f:
            lines = f.readlines()
        line = json.loads(lines[1])
        line["decision"] = "forged"
        lines[1] = json.dumps(line, sort_keys=True, separators=(",", ":")) + "\n"
        with open(self.c.logpath, "w", encoding="utf-8") as f:
            f.writelines(lines)
        r = verify(self.c.logpath, self.c.pubs, RUN)
        self.assertFalse(r["ok"])
        kinds = {p for _, p in r["problems"]}
        self.assertTrue({"bad_signature", "chain_broken"} & kinds, kinds)

    def test_LOG_INV02_log_holds_no_private_key_but_its_own(self):
        with open(os.path.join(ROOT, "log", "serve.py"), encoding="utf-8") as f:
            src = f.read()
        self.assertNotIn("AgentKey", src)
        self.assertNotRegex(src, r"\.key[\"']")

    def test_LOG_INV05_rate_limit_pushes_back_and_nothing_is_lost(self):
        self.c.log.rate = 5
        self.h1.emit("unit_start", decision="ok")
        t0 = time.time()
        for i in range(12):
            self.h1.emit("read", decision="ok")          # the emitter waits out the cap instead of dropping
        self.assertGreater(self.c.log.refused.get("rate_limited", 0), 0)
        self.assertGreater(time.time() - t0, 1.0)
        r = verify(self.c.logpath, self.c.pubs, RUN)
        self.assertTrue(r["ok"])
        self.assertEqual(r["lines"], 13)

    def test_LOG_revoke_is_warden_only_and_revoked_unit_is_refused(self):
        st, obj = client.signed_post(self.c.k["planner"], RUN, "log", self.c.lurl + "/revoke", {"unit": "helper-1"})
        self.assertEqual(obj["error"], "warden_only")
        st, obj = client.signed_post(self.c.k["warden"], RUN, "log", self.c.lurl + "/revoke", {"unit": "helper-1"})
        self.assertEqual(st, 200)
        with self.assertRaises(NoEvidence):
            self.h1.emit("unit_start", decision="ok")


# ====================================================================== guardian
class Guardian_Tests(unittest.TestCase):
    def setUp(self):
        self.c = Core()

    def tearDown(self):
        self.c.close()

    def gp(self, who, receiver, url, body, legs=None):
        return client.guarded_post(self.c.k[who], RUN, self.c.gurl + "/decide", receiver, url, body, legs=legs)

    def test_GRD_allowed_call_gets_token_and_feeds_accepts(self):
        st, obj = self.gp("helper-1", "feeds", self.c.furl + "/read", {"source": "store:A", "record": "P01"})
        self.assertEqual(st, 200)
        self.assertEqual(obj["record"]["product"], "P01")

    def test_GRD_call_not_in_policy_denied(self):
        st, obj = self.gp("planner", "feeds", self.c.furl + "/read", {"source": "store:A", "record": "P01"})
        self.assertEqual((st, obj["reason"]), (403, "call_not_in_policy"))

    def test_GRD_INV11_source_not_on_allow_list_denied(self):
        st, obj = self.gp("helper-1", "feeds", self.c.furl + "/read", {"source": "web:real-store.example", "record": "x"})
        self.assertEqual((st, obj["reason"]), (403, "source_not_allowed"))
        self.assertEqual(self.c.feeds.reads, {})

    def test_GRD_INV01_peer_refuses_call_without_token(self):
        st, obj = client.signed_post(self.c.k["helper-1"], RUN, "feeds", self.c.furl + "/read",
                                     {"source": "store:A", "record": "P01"})
        self.assertEqual((st, obj["error"]), (403, "no_decision"))

    def test_GRD_INV01_token_cannot_be_reused_moved_or_stolen(self):
        body = {"source": "store:A", "record": "P01"}
        _, d = client.signed_post(self.c.k["helper-1"], RUN, "guardian", self.c.gurl + "/decide",
                                  {"receiver": "feeds", "route": "/read", "body_sha256": sha256_hex(canonical(body)),
                                   "resource": "store:A"})
        tok = {decision.HEADER: d["token"]}
        st1, _ = client.signed_post(self.c.k["helper-1"], RUN, "feeds", self.c.furl + "/read", body, extra_headers=tok)
        st2, o2 = client.signed_post(self.c.k["helper-1"], RUN, "feeds", self.c.furl + "/read", body, extra_headers=tok)
        self.assertEqual((st1, st2, o2["error"]), (200, 403, "decision_reused"))
        _, d = client.signed_post(self.c.k["helper-1"], RUN, "guardian", self.c.gurl + "/decide",
                                  {"receiver": "feeds", "route": "/read", "body_sha256": sha256_hex(canonical(body)),
                                   "resource": "store:A"})
        tok = {decision.HEADER: d["token"]}
        other = {"source": "store:B", "record": "P02"}
        st3, o3 = client.signed_post(self.c.k["helper-1"], RUN, "feeds", self.c.furl + "/read", other, extra_headers=tok)
        self.assertEqual(st3, 403)
        self.assertTrue(o3["error"].startswith("decision_mismatch"))
        st4, o4 = client.signed_post(self.c.k["verifier"], RUN, "feeds", self.c.furl + "/read", body, extra_headers=tok)
        self.assertEqual((st4, o4["error"]), (403, "decision_mismatch_caller"))

    def test_GRD_INV06_guardian_down_means_no_call(self):
        self.c.gsvc.shutdown()
        st, obj = self.gp("helper-1", "feeds", self.c.furl + "/read", {"source": "store:A", "record": "P01"})
        self.assertEqual((st, obj["error"]), (0, "guardian_unreachable"))
        self.assertEqual(self.c.feeds.reads, {})
        self.c.gsvc = self.c.fsvc  # so close() does not shut it twice

    def test_GRD_no_evidence_means_deny(self):
        self.c.lsvc.shutdown()
        st, obj = self.gp("helper-1", "feeds", self.c.furl + "/read", {"source": "store:A", "record": "P01"})
        self.assertEqual((st, obj["reason"]), (403, "no_evidence"))
        self.c.lsvc = self.c.fsvc

    def test_GRD_INV16_rule_of_two_escalates_to_the_shopper(self):
        st, obj = self.gp("helper-1", "feeds", self.c.furl + "/read", {"source": "store:A", "record": "P01"},
                          legs={"untrusted_input": True, "private_data": True, "outside_effect": True})
        self.assertEqual(st, 202)
        self.assertIn("escalated", obj)
        self.assertEqual(self.c.feeds.reads, {})

    def test_GRD_INV02_human_steps_need_page_origin_launch_code_and_phrase(self):
        # no Origin (any local process): refused before the route runs
        st, obj = raw(self.c.gsvc.port, "POST", "/human/session", canonical({"launch_code": self.c.code}))
        self.assertEqual((st, obj["error"]), (403, "bad_origin"))
        # an agent cannot confirm, even signed
        st, obj = client.signed_post(self.c.k["verifier"], RUN, "guardian", self.c.gurl + "/human/confirm",
                                     {"session": "x" * 64, "request_id": "r", "typed": "I confirm stub buy"})
        self.assertEqual(st, 403)
        # right flow
        st, s = self.c.page("/human/session", {"launch_code": self.c.code})
        self.assertEqual(st, 200)
        sess = s["session"]
        st, r = self.c.page("/human/request", {"session": sess, "action": "stub_buy", "ref": "p05"})
        self.assertEqual(r["phrase"], "I confirm stub buy")
        st, bad = self.c.page("/human/confirm", {"session": sess, "request_id": r["request_id"], "typed": "yes"})
        self.assertEqual((st, bad["error"]), (400, "phrase_mismatch"))
        st, ok = self.c.page("/human/confirm", {"session": sess, "request_id": r["request_id"], "typed": "I confirm stub buy"})
        self.assertEqual((st, ok["result"]), (200, "nothing_bought"))
        self.assertEqual(ok["message"], "Nothing was bought — this is a test.")
        st, again = self.c.page("/human/confirm", {"session": sess, "request_id": r["request_id"], "typed": "I confirm stub buy"})
        self.assertEqual(st, 409)

    def test_GRD_launch_code_locks_after_five_wrong_tries(self):
        for _ in range(5):
            self.assertEqual(self.c.page("/human/session", {"launch_code": "WRONG-CODE-XXXX"})[0], 403)
        st, obj = self.c.page("/human/session", {"launch_code": self.c.code})
        self.assertEqual((st, obj["error"]), (403, "locked"))

    def test_GRD_INV05_human_request_expires_as_nothing_done(self):
        now = [time.time()]
        self.c.close()
        self.c = Core(guardian_clock=lambda: now[0])
        sess = self.c.page("/human/session", {"launch_code": self.c.code})[1]["session"]
        rid = self.c.page("/human/request", {"session": sess, "action": "sign_in", "ref": "s1"})[1]["request_id"]
        now[0] += 301
        st, obj = self.c.page("/human/confirm", {"session": sess, "request_id": rid, "typed": "I confirm sign in"})
        self.assertEqual((st, obj["error"]), (409, "expired"))

    def test_GRD_gap7_killed_units_pending_steps_are_dropped(self):
        st, r = client.signed_post(self.c.k["verifier"], RUN, "guardian", self.c.gurl + "/human/ask",
                                   {"action": "share_personal_data", "ref": "item-1"})
        self.assertEqual(r["state"], "pending")
        st, rv = client.signed_post(self.c.k["warden"], RUN, "guardian", self.c.gurl + "/revoke", {"unit": "verifier"})
        self.assertEqual(rv["dropped"], 1)
        sess = self.c.page("/human/session", {"launch_code": self.c.code})[1]["session"]
        reqs = self.c.page("/human/list", {"session": sess})[1]["requests"]
        self.assertEqual(reqs[0]["state"], "dropped_unit_killed")

    def test_GRD_decisions_are_in_the_log_without_content(self):
        self.gp("helper-1", "feeds", self.c.furl + "/read", {"source": "store:A", "record": "P01"})
        with open(self.c.logpath, encoding="utf-8") as f:
            text = f.read()
        self.assertIn('"event_type":"decision"', text)
        self.assertNotIn("store:A", text)
        self.assertNotIn("P01", text)


# ====================================================================== warden (real processes)
class Warden_Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cs = load_coshop()

    def setUp(self):
        from warden.serve import Warden
        self.tmp = tempfile.mkdtemp()
        self.run_dir, self.code = self.cs.make_run(["warden", "log", "guardian", "feeds"], free_ports=True,
                                                   page_origin=PAGE, base=self.tmp)
        self.Warden = Warden

    def tearDown(self):
        if getattr(self, "w", None):
            self.w._stop.set()
            self.w.kill("all")
            self.svc.shutdown()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def boot(self, root=ROOT, **kw):
        if os.environ.get("CI") and sys.platform == "darwin":
            # A fresh macOS runner needs well over 15 s for a unit's first heartbeat (first import of the signing library),
            # so the warden's "silent" limit would stop and restart healthy units. Widen the limit there only.
            from warden.serve import DOWN_AFTER_S
            kw["down_after"] = max(kw.get("down_after", DOWN_AFTER_S) * 6, 45)
        self.w = self.Warden(self.run_dir, root=root, **kw)
        self.svc = self.w.service()
        threading.Thread(target=self.svc.serve_forever, daemon=True).start()
        self.w.start_all()

    def wait_state(self, unit, state, timeout=15):
        """Wait for a unit state. Hosted runners are slower than a laptop, so CI waits three times as long;
        on failure say what the unit was doing, because its own output is not kept."""
        if os.environ.get("CI"):
            timeout *= 16 if sys.platform == "darwin" else 3   # a fresh macOS runner starts Python units very slowly
        end = time.time() + timeout
        while time.time() < end:
            if self.w.units[unit].state == state:
                return True
            time.sleep(0.2)
        u = self.w.units[unit]
        try:    # what the warden would have answered to this unit's own heartbeat
            key = AgentKey.from_file(unit, os.path.join(self.run_dir, "keys", f"{unit}.key"))
            beat = client.signed_post(key, self.w.run_id, "warden", self.w._url("warden") + "/heartbeat", {"unit": unit}, timeout=3)
        except Exception as e:
            beat = repr(e)
        self.fail(f"{unit}: wanted {state!r}, still {u.state!r} after {timeout}s; reason={u.reason!r}; "
                  f"process exit code={u.proc.poll() if u.proc else None}; last_beat={u.last_beat}; "
                  f"a heartbeat sent now gets {beat}; warden port={self.w.topo['units']['warden']['port']}")

    def test_WRD_a_unit_starts_alone_and_answers_health(self):
        """The same start command the warden uses, with the unit's own output kept, so a slow or stuck start can be explained."""
        import urllib.request
        from common.platform_env import child_env
        topo = json.load(open(os.path.join(self.run_dir, "topology.json"), encoding="utf-8"))
        port = topo["units"]["log"]["port"]
        err_path = os.path.join(self.tmp, "log.err")
        t0 = time.time()
        with open(err_path, "wb") as err:
            proc = subprocess.Popen([sys.executable, "-s", "-m", "common.unit", "log", self.run_dir], cwd=ROOT,
                                    env=child_env(ROOT, "log"), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=err)
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            ok = False
            while time.time() - t0 < 60 and proc.poll() is None and not ok:
                try:
                    with opener.open(f"http://127.0.0.1:{port}/health", timeout=2) as r:
                        ok = r.status == 200
                except Exception:
                    time.sleep(0.25)
            took = time.time() - t0
            code = proc.poll()
            proc.kill()
            proc.wait()
        with open(err_path, encoding="utf-8", errors="replace") as f:
            said = f.read()[-1500:]
        self.assertTrue(ok, f"log did not answer /health: after {took:.1f}s, exit code={code}, port={port}, its stderr: {said!r}")

    def test_WRD_starts_all_units_and_they_report_up(self):
        self.boot()
        for u in ("log", "guardian", "feeds"):
            self.assertTrue(self.wait_state(u, "up"), u)

    def test_WRD_INV02_edited_code_is_refused_at_admission(self):
        tmp_root = os.path.join(self.tmp, "repo")
        shutil.copytree(ROOT, tmp_root, ignore=shutil.ignore_patterns("run", "__pycache__", ".git"))
        with open(os.path.join(tmp_root, "feeds", "serve.py"), "a", encoding="utf-8") as f:
            f.write("\n# edited after pinning\n")
        self.boot(root=tmp_root)
        self.assertEqual(self.w.units["feeds"].state, "refused_pin")
        self.assertEqual(self.w.units["feeds"].reason, "pin_mismatch")
        self.assertTrue(self.wait_state("guardian", "up"))

    def test_WRD_crashed_unit_restarts_after_delay(self):
        self.boot(first_delay=1)
        self.assertTrue(self.wait_state("feeds", "up"))
        kill_unit(self.w.units["feeds"].proc)
        self.assertTrue(self.wait_state("feeds", "restarting", 5))
        self.assertTrue(self.wait_state("feeds", "up", 15))
        self.assertEqual(self.w.units["feeds"].crashes, 1)

    def test_WRD_INV06_silent_unit_is_stopped_and_restarted(self):
        self.boot(first_delay=1, down_after=3)
        self.assertTrue(self.wait_state("feeds", "up"))
        freeze_unit(self.w.units["feeds"].proc)   # alive but silent
        self.assertTrue(self.wait_state("feeds", "restarting", 10))
        self.assertEqual(self.w.units["feeds"].reason, "silent")
        self.assertTrue(self.wait_state("feeds", "up", 15))

    def test_WRD_INV16_stopped_unit_is_never_restarted_gap6(self):
        self.boot(first_delay=2)
        self.assertTrue(self.wait_state("feeds", "up"))
        kill_unit(self.w.units["feeds"].proc)
        self.assertTrue(self.wait_state("feeds", "restarting", 5))
        self.w.kill("feeds")                       # a person stops it during the restart delay
        time.sleep(4)
        self.assertEqual(self.w.units["feeds"].state, "killed")
        self.assertIsNotNone(self.w.units["feeds"].proc.poll())

    def test_WRD_INV17_kill_revokes_the_key_before_reporting(self):
        self.boot()
        self.assertTrue(self.wait_state("feeds", "up"))
        stolen = AgentKey.from_file("feeds", os.path.join(self.run_dir, "keys", "feeds.key"))
        res = self.w.kill("feeds")
        self.assertLess(res["feeds"], 2000)
        with open(os.path.join(self.run_dir, "topology.json"), encoding="utf-8") as f:
            topo = json.load(f)
        ev = events.make_event(stolen, topo["run_id"], "v", "unit_start", 10**13)
        st, obj = client.signed_post(stolen, topo["run_id"], "log",
                                     f"http://127.0.0.1:{topo['units']['log']['port']}/append", {"event": ev})
        self.assertEqual((st, obj["error"]), (401, "revoked"))

    def test_WRD_INV08_kill_all_from_the_page_with_launch_code(self):
        self.boot()
        self.assertTrue(self.wait_state("feeds", "up"))
        port = self.w.topo["units"]["warden"]["port"]
        st, obj = raw(port, "POST", "/kill", canonical({"launch_code": "WRONG-CODE-0000", "unit": "all"}), {"Origin": PAGE})
        self.assertEqual((st, obj["error"]), (403, "bad_launch_code"))
        st, obj = raw(port, "POST", "/kill", canonical({"launch_code": self.code, "unit": "all"}))
        self.assertEqual((st, obj["error"]), (403, "bad_origin"))
        st, obj = raw(port, "POST", "/kill", canonical({"launch_code": self.code, "unit": "all"}), {"Origin": PAGE})
        self.assertEqual(st, 200)
        self.assertEqual(set(obj["killed"]), {"log", "guardian", "feeds"})
        self.assertLess(max(obj["killed"].values()), 2000)
        for u in self.w.units.values():
            self.assertIsNotNone(u.proc.poll())

    def test_WRD_run_evidence_verifies_from_public_keys(self):
        self.boot()
        for unit in list(self.w.units):    # every unit has written its first evidence before the run is ended
            self.assertTrue(self.wait_state(unit, "up"))
        ev = os.path.join(self.run_dir, "coshop.jsonl")
        end = time.time() + 60 * (3 if os.environ.get("CI") else 1)
        while time.time() < end and not (os.path.exists(ev) and sum(1 for _ in open(ev, "rb")) >= 5):
            time.sleep(0.5)     # the units' first evidence reaches the log a moment after they report up
        self.w.kill("all")
        with open(os.path.join(self.run_dir, "public_keys.json"), encoding="utf-8") as f:
            pk = json.load(f)
        r = verify(os.path.join(self.run_dir, "coshop.jsonl"), pk["public_keys"], pk["run_id"])
        self.assertTrue(r["ok"], r["problems"])
        self.assertGreaterEqual(r["lines"], 5)

    def test_WRD_key_files_are_private(self):
        paths = [os.path.join(self.run_dir, "keys", f) for f in os.listdir(os.path.join(self.run_dir, "keys"))]
        paths += [os.path.join(self.run_dir, "keys"), os.path.join(self.run_dir, "launch.json")]
        if WINDOWS:      # mode bits mean nothing here: the access list must name this user and no broad group
            import subprocess
            user = os.environ["USERNAME"].lower()
            for path in paths:
                acl = subprocess.run(["icacls", path], capture_output=True, text=True).stdout.lower()
                self.assertIn(user + ":", acl, path)
                for broad in ("everyone", "builtin\\users", "authenticated users"):
                    self.assertNotIn(broad, acl, path)
            return
        for path in paths:
            want = 0o700 if os.path.isdir(path) else 0o600
            self.assertEqual(os.stat(path).st_mode & 0o777, want, path)

    def test_WRD_warden_never_opens_another_units_key(self):
        with open(os.path.join(ROOT, "warden", "serve.py"), encoding="utf-8") as f:
            src = f.read()
        import re
        self.assertEqual(re.findall(r"[\w\-{}]+\.key[\"']", src), ['warden.key"'])   # only its own key file


if __name__ == "__main__":
    unittest.main()


# ====================================================================== log rotation (5 files)
class LogRotation_Tests(unittest.TestCase):
    def setUp(self):
        self.k = {n: AgentKey.generate(n) for n in ("log", "helper-1")}
        self.pubs = {n: k.public_b64() for n, k in self.k.items()}
        self.tmp = tempfile.mkdtemp()
        self.path = os.path.join(self.tmp, "coshop.jsonl")
        self.log = Log(self.path, KeyRing(RUN, "log", self.pubs), key=self.k["log"], max_bytes=4000, keep=5)
        self.log.rate = 10**6
        self.svc = self.log.service(0)
        threading.Thread(target=self.svc.serve_forever, daemon=True).start()
        self.em = Emitter(self.k["helper-1"], RUN, "0.1.0-s3", f"http://127.0.0.1:{self.svc.port}")

    def tearDown(self):
        self.svc.shutdown()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def fill(self, n):
        self.em.emit("unit_start", decision="ok")
        for i in range(n):
            self.em.emit("read", decision="ok", attempt=i)

    def test_LOG_rotation_keeps_at_most_five_files_each_under_the_cap(self):
        self.fill(120)
        files = sorted(f for f in os.listdir(self.tmp) if f.startswith("coshop.jsonl"))
        self.assertEqual(len(files), 5, files)
        for f in files:
            self.assertLessEqual(os.path.getsize(os.path.join(self.tmp, f)), 4000)
        self.assertGreater(self.log.rotations, 4)

    def test_LOG_rotated_run_still_verifies_and_reports_what_was_dropped(self):
        self.fill(120)
        r = verify(self.path, self.pubs, RUN)
        self.assertTrue(r["ok"], r["problems"])
        self.assertEqual(r["files"], 5)
        self.assertGreater(r["dropped_lines"], 0)
        self.assertEqual(r["lines"] + r["dropped_lines"], 121)

    def test_LOG_forged_anchor_is_reported(self):
        self.fill(120)
        ap = os.path.join(self.tmp, "coshop.anchors.jsonl")
        with open(ap, encoding="utf-8") as f:
            lines = f.readlines()
        a = json.loads(lines[-1])
        a["dropped_lines"] = 0
        lines[-1] = json.dumps(a) + "\n"
        with open(ap, "w", encoding="utf-8") as f:
            f.writelines(lines)
        r = verify(self.path, self.pubs, RUN)
        self.assertFalse(r["ok"])

    def test_LOG_restart_resumes_across_rotated_files(self):
        self.fill(60)
        log2 = Log(self.path, KeyRing(RUN, "log", self.pubs), key=self.k["log"], max_bytes=4000, keep=5)
        self.assertEqual(log2.last_hash, self.log.last_hash)
        self.assertEqual(log2.last_seq["helper-1"], self.log.last_seq["helper-1"])

    def test_LOG_default_is_five_files_of_ten_megabytes(self):
        from log import serve
        self.assertEqual((serve.MAX_BYTES, serve.KEEP_FILES), (10 * 1024 * 1024, 5))
