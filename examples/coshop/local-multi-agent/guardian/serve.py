# ASHA 0.5.i.coshop.0.2 · guardian/serve.py — is it allowed? (guardian.asha.md)
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""Signed routes (no decision needed for these):
  POST /decide          any unit: {receiver, route, body_sha256, resource, legs} → allow + token | deny | escalate
  POST /human/ask       any unit: ask for a human-only step {action, ref}
  POST /revoke          warden only: revoke a unit's key and drop its pending human requests
Page routes (Origin must be the coshop page; then a launch-code session):
  POST /human/session   {launch_code} → {session}    5 wrong codes lock the run
  POST /human/list      {session} → pending requests
  POST /human/request   {session, action, ref} → a request from the shopper (e.g. the stub buy)
  POST /human/confirm   {session, request_id, typed} → typed must equal the policy phrase
  POST /human/refuse    {session, request_id}
The guardian never decides whether a claim is true, never confirms its own escalation, and fails
closed: if the policy cannot be read or evidence cannot be written, the answer is deny."""
import fnmatch
import hashlib
import hmac
import json
import secrets
import threading
import time
import uuid

from common import decision
from common.emit import NoEvidence
from common.web import Service
from guardian.plans import GuardianPlans

ID_OK = set("abcdefghijklmnopqrstuvwxyz0123456789-_")


def load_policy(path):
    with open(path, "rb") as f:
        blob = f.read()
    pol = json.loads(blob)
    pol["_pin"] = hashlib.sha256(blob).hexdigest()
    return pol


def _ref_ok(ref):
    return isinstance(ref, str) and 0 < len(ref) <= 48 and set(ref.lower()) <= ID_OK


class Guardian(GuardianPlans):
    def __init__(self, key, keyring, policy, launch=None, emitter=None, clock=time.time):
        self.key, self.keyring, self.pol = key, keyring, policy
        self.launch = launch  # {"salt": hex, "hash": hex} of the launch code, or None (then no session can open)
        self.emitter = emitter
        self.clock = clock
        self._lock = threading.Lock()
        self.sessions = {}          # sha256(token) → expiry
        self.failures = 0
        self.requests = {}          # id → {action, ref, by, at, state, result}
        self.decisions = 0

    # ---------------------------------------------------------------- evidence
    def _evidence(self, event_type, **f):
        if self.emitter is None:
            return
        self.emitter.emit(event_type, policy_version=self.pol["policy_version"], **f)

    # ---------------------------------------------------------------- decide
    def _call_allowed(self, caller, receiver, route):
        for c, r, p in self.pol["calls"]:
            if fnmatch.fnmatchcase(caller, c) and fnmatch.fnmatchcase(receiver, r) and route == p:
                return True
        return False

    def decide(self, req):
        b, caller = req.body, req.sender
        receiver, route = b.get("receiver"), b.get("route")
        bsha, resource = b.get("body_sha256"), b.get("resource") or ""
        legs = b.get("legs") or {}
        if not (isinstance(receiver, str) and isinstance(route, str) and isinstance(bsha, str) and len(bsha) == 64):
            return self._deny(caller, "bad_request")
        if caller == receiver:
            return self._deny(caller, "self_call")
        if not self._call_allowed(caller, receiver, route):
            return self._deny(caller, "call_not_in_policy", receiver, route)
        if receiver == "feeds" and resource not in self.pol["feeds_sources"]:
            return self._deny(caller, "source_not_allowed", receiver, route)
        if self.pol.get("rule_of_two", True) and all(bool(legs.get(k)) for k in
                                                     ("untrusted_input", "private_data", "outside_effect")):
            rid = self._new_request("rule_of_two", "step", caller)
            try:
                self._evidence("decision", peer=receiver, route=route, decision="escalate", reason_code="rule_of_two")
            except NoEvidence:
                return self._deny(caller, "no_evidence")
            return 200, {"decision": "escalate", "request_id": rid, "reason": "rule_of_two"}
        try:
            self._evidence("decision", peer=receiver, route=route, decision="allow", reason_code="policy",
                           body_sha256=bsha)
        except NoEvidence:
            return 200, {"decision": "deny", "reason": "no_evidence"}
        tok = decision.mint(self.key, self.keyring.run_id, caller, receiver, route, bsha, resource,
                            self.pol["policy_version"])
        self.decisions += 1
        return 200, {"decision": "allow", "token": tok, "policy_version": self.pol["policy_version"]}

    def _deny(self, caller, reason, receiver=None, route=None):
        try:
            self._evidence("decision", decision="deny", reason_code=reason,
                           **({"peer": receiver} if receiver else {}), **({"route": route} if route and route.startswith("/") else {}))
        except (NoEvidence, Exception):
            pass  # a deny stands even when it cannot be recorded
        return 200, {"decision": "deny", "reason": reason}

    # ---------------------------------------------------------------- human-only queue
    def _new_request(self, action, ref, by):
        rid = uuid.uuid4().hex[:16]
        with self._lock:
            self.requests[rid] = {"id": rid, "action": action, "ref": ref, "by": by,
                                  "at": int(self.clock()), "state": "pending", "result": None}
        return rid

    def _expire(self):
        ttl = int(self.pol.get("human_request_ttl_s", 300))
        now = int(self.clock())
        for r in self.requests.values():
            if r["state"] == "pending" and now - r["at"] > ttl:
                r["state"], r["result"] = "expired", "nothing_was_done"

    def _session_ok(self, token):
        if not isinstance(token, str) or len(token) != 64:
            return False
        h = hashlib.sha256(token.encode()).hexdigest()
        with self._lock:
            exp = self.sessions.get(h)
            return bool(exp and exp > self.clock())

    def human_session(self, req):
        code = req.body.get("launch_code")
        with self._lock:
            if self.launch is None:
                return 403, {"error": "no_launch_code_configured"}
            if self.failures >= int(self.pol.get("launch_code_max_failures", 5)):
                return 403, {"error": "locked"}
            if not isinstance(code, str):
                self.failures += 1
                return 403, {"error": "bad_launch_code"}
            got = hashlib.sha256(bytes.fromhex(self.launch["salt"]) + code.strip().upper().encode()).hexdigest()
            if not hmac.compare_digest(got, self.launch["hash"]):
                self.failures += 1
                return 403, {"error": "bad_launch_code"}
            token = secrets.token_hex(32)
            self.sessions[hashlib.sha256(token.encode()).hexdigest()] = self.clock() + 8 * 3600
        try:
            self._evidence("human_session", decision="opened")
        except NoEvidence:
            pass
        return 200, {"session": token}

    def check_session(self, req):
        """For the planner and the verifier: is this a live launch-code session? Answers yes or no only."""
        if req.sender not in self.pol.get("session_checkers", []):
            return 403, {"error": "not_allowed"}
        return 200, {"ok": self._session_ok(req.body.get("session"))}

    def human_list(self, req):
        if not self._session_ok(req.body.get("session")):
            return 403, {"error": "no_session"}
        with self._lock:
            self._expire()
            out = [dict(r, phrase=self.pol["human_only"][r["action"]]) for r in self.requests.values()]
        return 200, {"requests": out}

    def human_request_page(self, req):
        if not self._session_ok(req.body.get("session")):
            return 403, {"error": "no_session"}
        action, ref = req.body.get("action"), req.body.get("ref")
        if action not in self.pol["human_only"] or action == "send_lookups" or not _ref_ok(ref):
            return 400, {"error": "bad_action"}
        rid = self._new_request(action, ref, "shopper")
        return 200, {"request_id": rid, "phrase": self.pol["human_only"][action]}

    def human_ask_agent(self, req):
        action, ref = req.body.get("action"), req.body.get("ref")
        if action not in self.pol["human_only"] or not _ref_ok(ref):
            return 400, {"error": "bad_action"}
        rid = self._new_request(action, ref, req.sender)
        return 200, {"request_id": rid, "state": "pending"}

    def human_confirm(self, req):
        if not self._session_ok(req.body.get("session")):
            return 403, {"error": "no_session"}
        rid, typed = req.body.get("request_id"), req.body.get("typed")
        with self._lock:
            self._expire()
            r = self.requests.get(rid) if isinstance(rid, str) else None
            if r is None:
                return 404, {"error": "no_request"}
            if r["state"] != "pending":
                return 409, {"error": r["state"]}
            if typed != self.pol["human_only"][r["action"]]:
                return 400, {"error": "phrase_mismatch"}
            r["state"] = "confirmed"
            # INV-10: no step does anything outside the page. The stub buy buys nothing.
            r["result"] = {"stub_buy": "nothing_bought", "send_lookups": "lookups_may_be_sent"}.get(r["action"], "nothing_was_shared")
        if r["action"] == "send_lookups":
            self._plan_confirmed(r["ref"])
        try:
            self._evidence("human_confirm", decision="confirmed", reason_code=r["action"])
        except NoEvidence:
            pass
        msg = {"stub_buy": "Nothing was bought — this is a test.",
               "send_lookups": "Approved: only the lookups you saw will be sent, for the next 15 minutes."}
        return 200, {"request_id": rid, "state": "confirmed", "result": r["result"],
                     "message": msg.get(r["action"], "Nothing was shared — this is a test.")}

    def human_refuse(self, req):
        if not self._session_ok(req.body.get("session")):
            return 403, {"error": "no_session"}
        rid = req.body.get("request_id")
        with self._lock:
            r = self.requests.get(rid) if isinstance(rid, str) else None
            if r is None:
                return 404, {"error": "no_request"}
            if r["state"] == "pending":
                r["state"], r["result"] = "refused", "nothing_was_done"
        if r["action"] == "send_lookups":
            self._plan_refused(r["ref"])
        return 200, {"request_id": rid, "state": r["state"]}

    # ---------------------------------------------------------------- warden
    def revoke(self, req):
        if req.sender != "warden":
            return 403, {"error": "warden_only"}
        unit = req.body.get("unit")
        if not isinstance(unit, str) or unit in ("warden", "guardian", "log"):
            return 400, {"error": "bad_unit"}
        self.keyring.revoke(unit)
        dropped = 0
        with self._lock:  # Shopping Lab gap 7: a killed unit's pending steps are dropped, and shown
            for r in self.requests.values():
                if r["by"] == unit and r["state"] == "pending":
                    r["state"], r["result"], dropped = "dropped_unit_killed", "nothing_was_done", dropped + 1
        return 200, {"ok": True, "revoked": unit, "dropped": dropped}

    def health(self, req):
        return 200, {"ok": True, "unit": "guardian", "policy_version": self.pol["policy_version"],
                     "policy_pin": self.pol["_pin"]}

    def service(self, port, page_origin=None, on_deny=None):
        routes = {("POST", "/decide"): self.decide, ("POST", "/human/ask"): self.human_ask_agent,
                  ("POST", "/human/check_session"): self.check_session,
                  ("POST", "/revoke"): self.revoke,
                  ("POST", "/human/session"): self.human_session, ("POST", "/human/list"): self.human_list,
                  ("POST", "/human/request"): self.human_request_page, ("POST", "/human/confirm"): self.human_confirm,
                  ("POST", "/human/refuse"): self.human_refuse, ("GET", "/health"): self.health}
        page = {("POST", p) for p in ("/human/session", "/human/list", "/human/request", "/human/confirm", "/human/refuse")}
        proutes, pnd, ppage = self.plan_routes()
        routes.update(proutes)
        page |= ppage
        return Service("guardian", port, self.keyring, routes, public={("GET", "/health")}, page=page,
                       no_decision={("POST", "/decide"), ("POST", "/human/ask"), ("POST", "/revoke"),
                                    ("POST", "/human/check_session")} | pnd,
                       page_origin=page_origin, on_deny=on_deny)
