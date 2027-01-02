# ASHA 0.5.i.coshop.0.1 · tests/rig.py — the whole web in one process, each unit on its own free port
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
import hashlib
import http.client
import json
import os
import shutil
import tempfile
import threading
import time

from common.emit import Emitter
from common.signing import AgentKey, KeyRing, canonical
from feeds.serve import Feeds
from fetcher.serve import Fetcher, load_registry, standin_transport
from guardian.serve import Guardian, load_policy
from helper.serve import Helper
from log.serve import Log
from planner.serve import Planner
from verifier.serve import Verifier

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = "http://127.0.0.1:8800"
HELPERS = ["helper-1", "helper-2", "helper-3", "helper-4"]


def post(port, path, body, origin=PAGE):
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
    data = canonical(body)
    h = {"Host": f"127.0.0.1:{port}", "Content-Type": "application/json", "Content-Length": str(len(data))}
    if origin:
        h["Origin"] = origin
    c.putrequest("POST", path, skip_host=True, skip_accept_encoding=True)
    for k, v in h.items():
        c.putheader(k, v)
    c.endheaders(data)
    r = c.getresponse()
    d = r.read()
    c.close()
    return r.status, json.loads(d or b"{}")


class Web:
    def __init__(self, run_id="run-test-0003", refuse=None, code="TEST-CODE-0003", ai_url="http://127.0.0.1:19",
                 real=False, transport=None, fast_rates=True, policy=None):
        names = ["log", "guardian", "feeds", "fetcher", "planner", "verifier", "warden"] + HELPERS
        self.run_id, self.code = run_id, code
        self.k = {n: AgentKey.generate(n) for n in names}
        self.pubs = {n: k.public_b64() for n, k in self.k.items()}
        ring = lambda n: KeyRing(run_id, n, self.pubs)
        self.tmp = tempfile.mkdtemp()
        self.logpath = os.path.join(self.tmp, "coshop.jsonl")
        self.log = Log(self.logpath, ring("log"), key=self.k["log"])
        self.log.rate = 10**6
        svcs = {"log": self.log.service(0)}
        self.urls = {"log": f"http://127.0.0.1:{svcs['log'].port}"}
        em = lambda n: Emitter(self.k[n], run_id, "0.1.0-s3", self.urls["log"])
        salt = os.urandom(16)
        launch = {"salt": salt.hex(), "hash": hashlib.sha256(salt + code.encode()).hexdigest()}
        self.emitters = {n: em(n) for n in ["guardian", "fetcher", "planner", "verifier"] + HELPERS}
        pol = policy or load_policy(os.path.join(ROOT, "policy", "guardian.json"))
        self.guardian = Guardian(self.k["guardian"], ring("guardian"), pol, launch, self.emitters["guardian"])
        svcs["guardian"] = self.guardian.service(0, page_origin=PAGE)
        self.feeds = Feeds(refuse=refuse)
        svcs["feeds"] = self.feeds.service(0, ring("feeds"))
        # ports are needed before the agents are built: bind them first, then fill urls
        for n in ("guardian", "feeds"):
            self.urls[n] = f"http://127.0.0.1:{svcs[n].port}"
        reg = load_registry()
        if fast_rates:   # tests do not wait out the real rate limits; tests/test_stage7_real.py checks the limits themselves
            for src in reg["sources"].values():
                src["rate"] = {"requests": 10**6, "per_seconds": 1}
        self.transport = transport or standin_transport(os.path.join(ROOT, "tests", "fixtures", "real"))
        self.fetcher = Fetcher(self.k["fetcher"], ring("fetcher"), run_id, self.urls["guardian"], pol["egress"]["fetcher"],
                               self.emitters["fetcher"], real_data=real, transport=self.transport,
                               cache_dir=os.path.join(self.tmp, "cache"), registry=reg)
        svcs["fetcher"] = self.fetcher.service(0)
        self.planner = Planner(self.k["planner"], ring("planner"), self.urls, HELPERS, self.emitters["planner"], PAGE, ai_url=ai_url)
        self.verifier = Verifier(self.k["verifier"], ring("verifier"), self.urls, self.emitters["verifier"], PAGE, ai_url=ai_url)
        self.helpers = {h: Helper(h, self.k[h], ring(h), self.urls, self.emitters[h], ai_url=ai_url) for h in HELPERS}
        svcs["planner"] = self.planner.service(0)
        svcs["verifier"] = self.verifier.service(0)
        for h in HELPERS:
            svcs[h] = self.helpers[h].service(0)
        for n, s in svcs.items():
            self.urls[n] = f"http://127.0.0.1:{s.port}"
            threading.Thread(target=s.serve_forever, daemon=True).start()
        self.svcs = svcs
        for n in ["guardian", "fetcher", "planner", "verifier"] + HELPERS:
            self.emitters[n].emit("unit_start", decision="ok")
        st, s = post(svcs["guardian"].port, "/human/session", {"launch_code": code})
        self.session = s["session"]

    def shop(self, items, fault_rate=0, seed=7, timeout=180, asha_scores=True, engines=None):
        st, b = post(self.svcs["planner"].port, "/basket",
                     {"session": self.session, "items": items, "fault_rate": fault_rate, "seed": seed,
                      "asha_scores": asha_scores, "engines": engines or {}})
        if st != 200:
            raise AssertionError((st, b))
        end = time.time() + timeout
        while time.time() < end:
            st, a = post(self.svcs["verifier"].port, "/asks", {"session": self.session})
            if st != 200:
                raise AssertionError(("asks", st, a))
            mine = [x for x in a["asks"] if x["basket_id"] == b["basket_id"]]
            if len(mine) == len(items):
                return b, {x["item_id"]: x for x in mine}
            time.sleep(0.3)
        raise AssertionError("timed out waiting for asks")

    def real_plan(self, items, sources=("cpsc_recalls", "nvd_cves")):
        return post(self.svcs["planner"].port, "/real/plan", {"session": self.session, "items": items, "sources": list(sources)})

    def real(self, items, sources=("cpsc_recalls", "nvd_cves"), confirm=True, timeout=60):
        st, p = self.real_plan(items, sources)
        if st != 200:
            raise AssertionError((st, p))
        st, show = post(self.svcs["guardian"].port, "/plan/show", {"session": self.session, "plan_id": p["plan_id"]})
        if confirm:
            st, c = post(self.svcs["guardian"].port, "/human/confirm",
                         {"session": self.session, "request_id": p["request_id"], "typed": p["phrase"]})
            assert st == 200, c
        st, s = post(self.svcs["planner"].port, "/real/start", {"session": self.session, "plan_id": p["plan_id"]})
        if st != 200:
            return p, show, (st, s), None
        end = time.time() + timeout
        while time.time() < end:
            st, a = post(self.svcs["verifier"].port, "/real/asks", {"session": self.session, "plan_id": p["plan_id"]})
            if st == 200 and a["pending"] == 0:
                return p, show, (200, s), {x["item_id"]: x for x in a["asks"]}
            time.sleep(0.2)
        raise AssertionError("timed out waiting for real asks")

    def log_lines(self):
        with open(self.logpath, encoding="utf-8") as f:
            return [json.loads(l) for l in f]

    def close(self):
        for s in self.svcs.values():
            s.shutdown()
        shutil.rmtree(self.tmp, ignore_errors=True)


BASKET = [
    {"need": "smart lock", "budget_usd": 250, "limits": ["no subscription"]},
    {"need": "AI security camera", "budget_usd": 250, "limits": ["works offline"]},
    {"need": "robot vacuum", "budget_usd": 450, "limits": ["no recalls"]},
    {"need": "smart speaker", "budget_usd": 230, "limits": []},
    {"need": "smart thermostat", "budget_usd": 210, "limits": []},
]


def fact(asks, product, store, field):
    """The verifier's verdict on one field of one listing, wherever it appears in the asks."""
    for a in asks.values():
        for row in a["shortlist"] + a["excluded"]:
            if row["product"] == product and row["store"] == store:
                for f in row["facts"]:
                    if f["field"] == field:
                        return f
    return None
