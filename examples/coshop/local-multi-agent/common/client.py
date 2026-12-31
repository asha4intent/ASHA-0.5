# ASHA 0.5.i.coshop.0.1 · common/client.py — signed calls, guardian first, local only, fail closed
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""Outbound calls between units.

- Only http://127.0.0.1:<port>/... is allowed; anything else is refused before a socket opens.
- System proxies are ignored, so nothing is routed off the computer.
- guarded_post asks the guardian first. No decision (deny, escalate, guardian down) → no call.
- One attempt only. A refusal from a source (401, 403, 429, 451) becomes "could not check"
  and is never retried here by any route (INV-11). Whether to re-ask is the verifier's call,
  and its avoid list then names the refused source.
"""
import json
import re
import urllib.error
import urllib.request

from . import decision
from .signing import AgentKey, canonical, sha256_hex

_LOCAL = re.compile(r"^http://127\.0\.0\.1:(\d{2,5})(/[A-Za-z0-9_/\-]*)$")
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))
REFUSAL_STATUSES = {401: "refused_401", 403: "refused_403", 429: "refused_429", 451: "refused_451"}


class NotLocal(ValueError):
    pass


def _split(url):
    m = _LOCAL.match(url)
    if not m:
        raise NotLocal("only http://127.0.0.1 is allowed")
    return m.group(1), m.group(2)


def signed_post(key: AgentKey, run_id: str, receiver: str, url: str, body: dict, timeout=10.0,
                extra_headers=None):
    """Returns (status, obj). status 0 means unreachable (callers fail closed)."""
    port, route = _split(url)
    data = canonical(body)
    headers = {"Content-Type": "application/json", "Host": f"127.0.0.1:{port}"}
    headers.update(key.sign_call(run_id, receiver, route, data))
    if extra_headers:
        headers.update(extra_headers)
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    try:
        with _OPENER.open(req, timeout=timeout) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        try:
            obj = json.loads(e.read() or b"{}")
        except ValueError:
            obj = {}
        return e.code, obj
    except (urllib.error.URLError, OSError, ValueError):
        return 0, {"error": "unreachable"}


def guarded_post(key: AgentKey, run_id: str, guardian_url: str, receiver: str, url: str, body: dict,
                 legs=None, timeout=10.0):
    """Ask the guardian, then make the call with its decision token.
    Returns (status, obj). A guardian deny gives (403, {"error": "guardian_deny", "reason": …});
    escalate gives (202, {"escalated": request_id}); guardian down gives (0, {"error": "guardian_unreachable"})."""
    _, route = _split(url)
    resource = body.get("source") if isinstance(body.get("source"), str) else ""
    ask = {"receiver": receiver, "route": route, "body_sha256": sha256_hex(canonical(body)),
           "resource": resource, "legs": legs or {}}
    st, d = signed_post(key, run_id, "guardian", guardian_url, ask, timeout=timeout)
    if st == 0:
        return 0, {"error": "guardian_unreachable"}
    if st != 200 or d.get("decision") not in ("allow", "escalate"):
        return 403, {"error": "guardian_deny", "reason": d.get("reason") or d.get("error", "unknown")}
    if d["decision"] == "escalate":
        return 202, {"escalated": d.get("request_id")}
    return signed_post(key, run_id, receiver, url, body, timeout=timeout,
                       extra_headers={decision.HEADER: d["token"]})


def read_source(key: AgentKey, run_id: str, guardian_url: str, feeds_url: str, request: dict, timeout=10.0):
    """Read one record from the feeds unit. Returns
    {"status": "ok", "record": {...}, "source": id, "meta": {...}} or
    {"status": "could_not_check", "reason": code, "source": id}. At most one request reaches the feeds."""
    status, obj = guarded_post(key, run_id, guardian_url, "feeds", feeds_url, request, timeout=timeout)
    source = request.get("source", "")
    if status == 200 and isinstance(obj, dict) and "record" in obj:
        return {"status": "ok", "record": obj["record"], "source": source, "meta": obj.get("source", {})}
    if status == 403 and obj.get("error") == "guardian_deny":
        return {"status": "could_not_check", "reason": "guardian_deny", "source": source}
    if status in REFUSAL_STATUSES:
        return {"status": "could_not_check", "reason": REFUSAL_STATUSES[status], "source": source}
    if status == 0:
        return {"status": "could_not_check", "reason": obj.get("error", "unreachable"), "source": source}
    return {"status": "could_not_check", "reason": f"http_{status}", "source": source}
