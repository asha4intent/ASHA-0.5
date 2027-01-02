# ASHA 0.5.i.coshop.0.2 · helper/real.py — real checks: run one product's lookups through the fetcher
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""Signed route (planner only): POST /real/check {plan_id, item_id, maker, model, lookups:[{lookup_id, source}]}
The helper sends the fetcher ids only (plan, lookup): it cannot choose or change what is looked up.
It passes the fetcher's answers to the verifier as they came; it decides nothing about them."""
from common.client import guarded_post
from common.emit import NoEvidence

MAX_RECORDS_PASSED = 25


class RealHelper:
    def real_check(self, req):
        if req.sender != "planner":
            return 403, {"error": "planner_only"}
        b = req.body
        pid, iid, lookups = b.get("plan_id"), b.get("item_id"), b.get("lookups")
        if not (isinstance(pid, str) and isinstance(iid, str) and isinstance(lookups, list)):
            return 400, {"error": "bad_request"}
        results = []
        for lk in lookups[:8]:
            st, r = guarded_post(self.key, self.run_id, self.urls["guardian"] + "/decide", "fetcher",
                                 self.urls["fetcher"] + "/lookup", {"plan_id": pid, "lookup_id": lk.get("lookup_id")},
                                 timeout=90)
            if st != 200 or not isinstance(r, dict):
                r = {"source": lk.get("source"), "status": "could_not_check",
                     "reason": (r.get("error") if isinstance(r, dict) else None) or f"fetcher_{st}"}
            r = dict(r, lookup_id=lk.get("lookup_id"))
            if isinstance(r.get("records"), list):
                r["records"] = r["records"][:MAX_RECORDS_PASSED]
            results.append(r)
            try:
                self._ev("real_lookup", chunk_id=pid, source_id=str(lk.get("source"))[:48],
                         decision=r.get("status", "could_not_check")[:48], count=len(r.get("records") or []))
            except NoEvidence:
                return 503, {"error": "no_evidence"}
        st, _ = guarded_post(self.key, self.run_id, self.urls["guardian"] + "/decide", "verifier",
                             self.urls["verifier"] + "/real/result",
                             {"plan_id": pid, "item_id": iid, "results": results}, timeout=180)
        return (200, {"ok": True}) if st == 200 else (502, {"error": "verifier_refused"})

    def real_routes(self):
        return {("POST", "/real/check"): self.real_check}
