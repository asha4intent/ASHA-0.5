# ASHA 0.5.i.coshop.0.1 · common/decision.py — guardian decision tokens (guardian INV-01)
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""A decision token is the guardian's signed "allow" for one call: this caller, this receiver,
this route, this body, this resource, for 30 seconds, once. Receivers check it with the
guardian's public key, so no unit can mint one and no token can be reused or moved."""
import base64
import json
import secrets
import threading
import time

from .signing import AgentKey, canonical

HEADER = "X-Coshop-Decision"
TTL_S = 30


def mint(guardian_key: AgentKey, run_id, caller, receiver, route, body_sha256, resource, policy_version):
    claims = {"run": run_id, "caller": caller, "receiver": receiver, "route": route,
              "body_sha256": body_sha256, "resource": resource or "", "exp": int(time.time()) + TTL_S,
              "nonce": secrets.token_hex(12), "policy_version": policy_version}
    raw = canonical(claims)
    return base64.urlsafe_b64encode(raw).decode() + "." + guardian_key.sign(raw)


class NonceCache:
    def __init__(self):
        self._seen = {}
        self._lock = threading.Lock()

    def use(self, nonce, exp):
        now = int(time.time())
        with self._lock:
            for n in [n for n, e in self._seen.items() if e < now]:
                del self._seen[n]
            if nonce in self._seen:
                return False
            self._seen[nonce] = exp
            return True


def check(keyring, nonces: NonceCache, token, run_id, caller, receiver, route, body_sha256, resource):
    """Returns (ok, reason_code, claims)."""
    if not token or "." not in token:
        return False, "no_decision", None
    head, sig = token.split(".", 1)
    try:
        raw = base64.urlsafe_b64decode(head.encode())
        claims = json.loads(raw)
    except (ValueError, TypeError):
        return False, "bad_decision", None
    if canonical(claims) != raw:
        return False, "bad_decision", None
    if not keyring.verify_detached("guardian", raw, sig):
        return False, "bad_decision_signature", None
    want = {"run": run_id, "caller": caller, "receiver": receiver, "route": route,
            "body_sha256": body_sha256, "resource": resource or ""}
    for k, v in want.items():
        if claims.get(k) != v:
            return False, f"decision_mismatch_{k}", None
    if int(claims.get("exp", 0)) < int(time.time()):
        return False, "decision_expired", None
    if not nonces.use(claims.get("nonce", ""), int(claims["exp"])):
        return False, "decision_reused", None
    return True, "ok", claims
