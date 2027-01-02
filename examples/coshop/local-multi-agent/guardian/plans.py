# ASHA 0.5.i.coshop.0.2 · guardian/plans.py — lookup plans the shopper previews and confirms (guardian.asha.md)
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""Signed routes:
  POST /plan/propose  planner only  {lookups:[{lookup_id, item_id, source, params}]} → {plan_id, request_id, phrase}
  POST /plan/lookup   fetcher only  {plan_id, lookup_id} → {source, params} only for a confirmed, unexpired plan
  POST /plan/check    fetcher, planner, verifier  {plan_id} → {ok}
Page route (launch-code session):
  POST /plan/show     {session, plan_id} → exactly what would be sent, host by host, for the preview

A plan is the whole list of lookups for one basket. The shopper sees it from the guardian, not from the
agent that wrote it, and confirms it with a typed phrase (human-only step "send_lookups"). Each lookup's
source and parameter names must be in the pinned policy (real_sources). Nothing in a plan can be changed
after it is proposed; the fetcher reads queries from here, by id, and from nowhere else."""
import re
import threading
import uuid

from common.emit import NoEvidence

ID = re.compile(r"^[a-z0-9][a-z0-9_-]{0,47}$")


class GuardianPlans:
    def _plans_init(self):
        if not hasattr(self, "plans"):
            self.plans = {}
            self._plan_lock = threading.Lock()

    def _plan_ok(self, p):
        return p is not None and p["state"] == "confirmed" and self.clock() - p["confirmed_at"] <= int(self.pol.get("plan_ttl_s", 900))

    def plan_propose(self, req):
        self._plans_init()
        if req.sender != "planner":
            return 403, {"error": "planner_only"}
        lookups = req.body.get("lookups")
        real = self.pol.get("real_sources", {})
        if not isinstance(lookups, list) or not 0 < len(lookups) <= int(self.pol.get("plan_max_lookups", 40)):
            return 400, {"error": "bad_lookups"}
        held = {}
        for lk in lookups:
            if not isinstance(lk, dict):
                return 400, {"error": "bad_lookup"}
            lid, iid, sid, params = lk.get("lookup_id"), lk.get("item_id"), lk.get("source"), lk.get("params")
            if not (isinstance(lid, str) and ID.match(lid) and isinstance(iid, str) and ID.match(iid)) or lid in held:
                return 400, {"error": "bad_lookup_id"}
            if sid not in real or not isinstance(params, dict):
                return 400, {"error": "source_not_in_policy"}
            if any(k not in real[sid]["params"] or not isinstance(v, str) or len(v) > 120 for k, v in params.items()):
                return 400, {"error": "param_not_in_policy"}
            held[lid] = {"item_id": iid, "source": sid, "params": dict(params)}
        pid = "plan-" + uuid.uuid4().hex[:12]
        rid = self._new_request("send_lookups", pid, "planner")
        with self._plan_lock:
            self.plans[pid] = {"lookups": held, "state": "pending", "request_id": rid, "confirmed_at": 0}
        try:
            self._evidence("plan_proposed", decision="pending", count=len(held), chunk_id=pid)
        except NoEvidence:
            return 503, {"error": "no_evidence"}
        return 200, {"plan_id": pid, "request_id": rid, "phrase": self.pol["human_only"]["send_lookups"]}

    def _plan_confirmed(self, plan_id):
        """Called when the shopper confirms the send_lookups request."""
        self._plans_init()
        with self._plan_lock:
            p = self.plans.get(plan_id)
            if p and p["state"] == "pending":
                p["state"], p["confirmed_at"] = "confirmed", self.clock()
        try:
            self._evidence("plan_confirmed", decision="confirmed", chunk_id=plan_id)
        except NoEvidence:
            pass

    def _plan_refused(self, plan_id):
        self._plans_init()
        with self._plan_lock:
            p = self.plans.get(plan_id)
            if p and p["state"] == "pending":
                p["state"] = "refused"

    def plan_lookup(self, req):
        self._plans_init()
        if req.sender != "fetcher":
            return 403, {"error": "fetcher_only"}
        with self._plan_lock:
            p = self.plans.get(req.body.get("plan_id"))
            if not self._plan_ok(p):
                return 403, {"error": "plan_not_confirmed"}
            lk = p["lookups"].get(req.body.get("lookup_id"))
        if lk is None:
            return 404, {"error": "no_lookup"}
        return 200, {"source": lk["source"], "params": dict(lk["params"])}

    def plan_check(self, req):
        self._plans_init()
        if req.sender not in ("fetcher", "planner", "verifier"):
            return 403, {"error": "not_allowed"}
        with self._plan_lock:
            return 200, {"ok": self._plan_ok(self.plans.get(req.body.get("plan_id")))}

    def plan_show(self, req):
        self._plans_init()
        if not self._session_ok(req.body.get("session")):
            return 403, {"error": "no_session"}
        real = self.pol.get("real_sources", {})
        with self._plan_lock:
            p = self.plans.get(req.body.get("plan_id"))
            if p is None:
                return 404, {"error": "no_plan"}
            rows = [{"lookup_id": lid, "item_id": lk["item_id"], "source": lk["source"],
                     "host": real[lk["source"]]["host"], "sends": dict(lk["params"])} for lid, lk in sorted(p["lookups"].items())]
            return 200, {"plan_id": req.body.get("plan_id"), "state": p["state"], "request_id": p["request_id"],
                         "phrase": self.pol["human_only"]["send_lookups"], "lookups": rows,
                         "valid_for_s": int(self.pol.get("plan_ttl_s", 900))}

    def plan_routes(self):
        return ({("POST", "/plan/propose"): self.plan_propose, ("POST", "/plan/lookup"): self.plan_lookup,
                 ("POST", "/plan/check"): self.plan_check, ("POST", "/plan/show"): self.plan_show},
                {("POST", "/plan/propose"), ("POST", "/plan/lookup"), ("POST", "/plan/check")},
                {("POST", "/plan/show")})
