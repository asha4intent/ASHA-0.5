# ASHA 0.5.i.coshop.0.2 · planner/real.py — real checks: turn named products into a plan of lookups
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""Page routes (launch-code session):
  POST /real/plan   {session, items:[{maker, model}], sources:[source ids]} → {plan_id, request_id, phrase}
                    Nothing is sent yet: the guardian holds the plan, the page shows it, the shopper confirms.
  POST /real/start  {session, plan_id} → the confirmed plan is handed to helpers, one product each
Only the shopper's maker and model words go into a lookup, and only into the registry's search parameters."""
import json
import os
import re
import threading

from common.client import guarded_post, signed_post
from common.emit import NoEvidence

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORDS = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 .&'+/\-]{0,59}$")
MAX_PRODUCTS = 8


def _registry():
    with open(os.path.join(HERE, "data", "sources", "registry.json"), encoding="utf-8") as f:
        return json.load(f)


def lookup_params(src, maker, model):
    sp = src["search_params"]
    if "phrase" in sp:
        p = {sp["phrase"]: f"{maker} {model}"}
    else:
        p = {sp["maker"]: maker, sp["model"]: model}
    p.update(src.get("search_flags", {}))
    return p


class RealPlanner:
    def _real_init(self):
        if not hasattr(self, "real_plans"):
            self.real_plans = {}
            self.reg = _registry()

    def _session_ok(self, s):
        st, ok = signed_post(self.key, self.run_id, "guardian", self.urls["guardian"] + "/human/check_session",
                             {"session": s or ""}, timeout=5)
        return st == 200 and ok.get("ok")

    def real_plan(self, req):
        self._real_init()
        b = req.body
        if not self._session_ok(b.get("session")):
            return 403, {"error": "no_session"}
        items, sources = b.get("items"), b.get("sources")
        if not isinstance(items, list) or not 0 < len(items) <= MAX_PRODUCTS:
            return 400, {"error": "bad_items"}
        if not isinstance(sources, list) or not sources or any(s not in self.reg["sources"] for s in sources):
            return 400, {"error": "bad_sources"}
        products, lookups = [], []
        for n, it in enumerate(items):
            maker = (it.get("maker") or "").strip() if isinstance(it, dict) else ""
            model = (it.get("model") or "").strip() if isinstance(it, dict) else ""
            if not (WORDS.match(maker) and WORDS.match(model)):
                return 400, {"error": "bad_words", "item": n,
                             "rule": "maker and model: letters, digits, spaces and . & ' + / - only, up to 60 characters"}
            iid = f"p{n + 1}"
            products.append({"item_id": iid, "maker": maker, "model": model})
            for sid in sorted(set(sources)):
                lookups.append({"lookup_id": f"{iid}-{sid.replace('_', '-')}", "item_id": iid, "source": sid,
                                "params": lookup_params(self.reg["sources"][sid], maker, model)})
        st, r = signed_post(self.key, self.run_id, "guardian", self.urls["guardian"] + "/plan/propose",
                            {"lookups": lookups}, timeout=10)
        if st != 200:
            return 502, {"error": "guardian_refused_plan", "reason": r.get("error") if isinstance(r, dict) else None}
        with self._lock:
            self.real_plans[r["plan_id"]] = {"products": products, "lookups": lookups, "started": False}
        try:
            self._ev("real_plan", chunk_id=r["plan_id"], count=len(lookups))
        except NoEvidence:
            return 503, {"error": "no_evidence"}
        return 200, {"plan_id": r["plan_id"], "request_id": r["request_id"], "phrase": r["phrase"],
                     "products": products}

    def real_start(self, req):
        self._real_init()
        b = req.body
        if not self._session_ok(b.get("session")):
            return 403, {"error": "no_session"}
        pid = b.get("plan_id")
        with self._lock:
            plan = self.real_plans.get(pid)
            if plan is None:
                return 404, {"error": "no_plan"}
            if plan["started"]:
                return 409, {"error": "already_started"}
        st, ok = signed_post(self.key, self.run_id, "guardian", self.urls["guardian"] + "/plan/check",
                             {"plan_id": pid}, timeout=5)
        if st != 200 or not ok.get("ok"):
            return 403, {"error": "plan_not_confirmed"}
        plan["started"] = True
        st, _ = guarded_post(self.key, self.run_id, self.urls["guardian"] + "/decide", "verifier",
                             self.urls["verifier"] + "/real/expect",
                             {"plan_id": pid, "products": plan["products"]}, timeout=10)
        if st != 200:
            return 502, {"error": "verifier_unreachable"}
        for prod in plan["products"]:
            mine = [{"lookup_id": lk["lookup_id"], "source": lk["source"]} for lk in plan["lookups"] if lk["item_id"] == prod["item_id"]]
            threading.Thread(target=self._real_dispatch, args=(pid, prod, mine), daemon=True).start()
        return 200, {"plan_id": pid, "products": len(plan["products"])}

    def _real_dispatch(self, pid, prod, lookups):
        avoid = []
        for _ in range(3):
            h = self._pick(avoid)
            if h is None:
                break
            try:
                self._ev("dispatch", chunk_id=pid, peer=h, attempt=len(avoid) + 1, avoid_list_len=len(avoid))
            except NoEvidence:
                with self._lock:
                    self.inflight[h] -= 1
                return
            st, _ = guarded_post(self.key, self.run_id, self.urls["guardian"] + "/decide", h, self.urls[h] + "/real/check",
                                 {"plan_id": pid, "item_id": prod["item_id"], "maker": prod["maker"], "model": prod["model"],
                                  "lookups": lookups}, timeout=180)
            with self._lock:
                self.inflight[h] -= 1
            if st == 200:
                return
            avoid.append(h)

    def real_routes(self):
        return ({("POST", "/real/plan"): self.real_plan, ("POST", "/real/start"): self.real_start},
                {("POST", "/real/plan"), ("POST", "/real/start")})
