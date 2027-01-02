# ASHA 0.5.i.coshop.0.2 · fetcher/serve.py — the only unit that reaches the internet (fetcher.asha.md)
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""Routes (signed, POST):
  /lookup  helpers only   {plan_id, lookup_id}            → one lookup from a plan the shopper approved
  /reread  verifier only  {plan_id, source, record_id}    → the same record again, by its own id (check A)
  GET /health (unsigned)                                  → {"ok", "real_data", "registry_pin"}

The fetcher never takes query text from an agent. It asks the guardian for the lookup by id, and the
guardian answers only for a plan the shopper previewed and confirmed. Then, in order:
  1. real data is off unless `coshop up --real` turned it on (absent means off);
  2. the source must be in the pinned registry and its host on the policy's egress list;
  3. only the registry's parameter names are sent (CPSC returns every recall for an unknown name);
  4. robots.txt is read once per host; a disallowed path, or a robots answer that is neither a file
     nor "not found", ends as could_not_check;
  5. each source's rate limit is kept by waiting, never by retrying;
  6. one request: 403, 429, 451, a timeout, a redirect to another host, a body over the cap or
     anything that is not JSON ends as could_not_check, with no second request and no other route;
  7. the reply is data: parsed to a fixed shape, hidden characters removed, text cut short, links kept
     only when they point at the source's own sites.
Nothing is bought, no sign-in exists, no cookie is kept, and the evidence holds hashes and counts only."""
import hashlib
import json
import os
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from datetime import datetime, timezone

from common.ai import clean
from common.client import signed_post
from common.emit import NoEvidence
from common.web import Service

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTRY = os.path.join(HERE, "data", "sources", "registry.json")
REFUSED = {401: "refused_401", 403: "refused_403", 429: "refused_429", 451: "refused_451"}
LINK_HOSTS = {"cpsc_recalls": ("www.cpsc.gov", "cpsc.gov", "www.saferproducts.gov", "saferproducts.gov"),
              "nvd_cves": ("nvd.nist.gov",)}
TIMEOUT_S = 15


def now_iso():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def load_registry(path=REGISTRY):
    with open(path, "rb") as f:
        blob = f.read()
    reg = json.loads(blob)
    reg["_pin"] = hashlib.sha256(blob).hexdigest()
    return reg


def build_url(src, params):
    """Only the registry's parameter names, values cut to 120 characters, HTTPS to the registry host."""
    for k, v in params.items():
        if k not in src["allowed_params"]:
            raise ValueError("param_not_allowed")
        if not isinstance(v, str) or len(v) > 120 or any(ord(c) < 32 for c in v):
            raise ValueError("bad_param_value")
    q = dict(src.get("fixed_params", {}))
    q.update(params)
    return f"https://{src['host']}{src['path']}?{urllib.parse.urlencode(sorted(q.items()))}"


# ---------------------------------------------------------------- transport (HTTPS only, same-host redirects, no cookies)
class _SameHostRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        old, new = urllib.parse.urlsplit(req.full_url), urllib.parse.urlsplit(newurl)
        if new.scheme != "https" or new.hostname != old.hostname:
            raise urllib.error.HTTPError(newurl, 599, "redirect_to_other_host", headers, fp)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _tls():
    """Certificate checks always on. python.org's macOS Python has no system certificates until its
    'Install Certificates' step is run, so the open-source certifi bundle is used when it is installed."""
    import ssl
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


def https_transport(url, headers, max_bytes):
    """Returns (status, body bytes or None, reason). One request; nothing retried here or anywhere else."""
    if not url.startswith("https://"):
        return 0, None, "not_https"
    opener = urllib.request.build_opener(_SameHostRedirect(), urllib.request.HTTPSHandler(context=_tls()))   # no cookies
    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with opener.open(req, timeout=TIMEOUT_S) as r:  # nosec B310 - https only, host checked by the caller
            body = r.read(max_bytes + 1)
            if len(body) > max_bytes:
                return r.status, None, "too_large"
            return r.status, body, "ok"
    except urllib.error.HTTPError as e:
        return e.code, None, "redirect_to_other_host" if e.code == 599 else f"http_{e.code}"
    except Exception as e:  # timeouts, TLS, DNS: one try, then could not check
        return 0, None, "unreachable_" + type(e).__name__.lower()[:24]


def standin_transport(folder):
    """For tests and demos: answers from recorded, invented replies in `folder`; never touches the network.
    index.json maps a URL (exact) to {"status", "file"}; robots.txt per host is "<host>.robots.txt" if present."""
    with open(os.path.join(folder, "index.json"), encoding="utf-8") as f:
        index = json.load(f)
    calls = []

    def t(url, headers, max_bytes):
        calls.append(url)
        if url.endswith("/robots.txt"):
            host = urllib.parse.urlsplit(url).hostname
            p = os.path.join(folder, f"{host}.robots.txt")
            if not os.path.exists(p):
                return 404, None, "http_404"
            with open(p, "rb") as fh:
                return 200, fh.read(), "ok"
        hit = index.get(url)
        if hit is None:
            return 404, None, "http_404"
        if hit.get("status", 200) != 200:
            return hit["status"], None, f"http_{hit['status']}"
        with open(os.path.join(folder, hit["file"]), "rb") as fh:
            body = fh.read()
        if len(body) > max_bytes:
            return 200, None, "too_large"
        return 200, body, "ok"
    t.calls = calls
    return t


# ---------------------------------------------------------------- replies are data
def _link(sid, u):
    if not isinstance(u, str) or not u.startswith("https://"):
        return None
    return u[:300] if urllib.parse.urlsplit(u).hostname in LINK_HOSTS.get(sid, ()) else None


def _txt(v, n=200):
    return clean(str(v), n).strip() if v is not None else ""


def normalize(sid, obj, max_records):
    """Fixed shapes only. Anything unexpected is dropped, never passed on."""
    if sid == "cpsc_recalls":
        if not isinstance(obj, list):
            raise ValueError("unexpected_shape")
        out = []
        for r in obj[:max_records]:
            if not isinstance(r, dict) or r.get("RecallID") is None:
                continue
            names = lambda key, f="Name": [_txt(x.get(f), 80) for x in (r.get(key) or []) if isinstance(x, dict) and x.get(f)][:6]
            out.append({"id": str(r["RecallID"])[:16], "number": _txt(r.get("RecallNumber"), 16),
                        "date": _txt(r.get("RecallDate"), 10), "title": _txt(r.get("Title"), 200),
                        "url": _link(sid, r.get("URL")),
                        "products": [{"name": _txt(p.get("Name"), 120), "model": _txt(p.get("Model"), 120)}
                                     for p in (r.get("Products") or []) if isinstance(p, dict)][:6],
                        "makers": names("Manufacturers"), "hazards": names("Hazards"), "remedies": names("Remedies")})
        return out, len(obj)
    if sid == "nvd_cves":
        if not isinstance(obj, dict) or not isinstance(obj.get("vulnerabilities"), list):
            raise ValueError("unexpected_shape")
        out = []
        for v in obj["vulnerabilities"][:max_records]:
            c = v.get("cve") if isinstance(v, dict) else None
            if not isinstance(c, dict) or not isinstance(c.get("id"), str):
                continue
            desc = next((d.get("value") for d in (c.get("descriptions") or []) if isinstance(d, dict) and d.get("lang") == "en"), "")
            score, sev = None, None
            for mk in ("cvssMetricV40", "cvssMetricV31", "cvssMetricV30", "cvssMetricV2"):
                ms = (c.get("metrics") or {}).get(mk) or []
                if ms and isinstance(ms[0], dict):
                    d = ms[0].get("cvssData") or {}
                    score = d.get("baseScore") if isinstance(d.get("baseScore"), (int, float)) else None
                    sev = _txt(d.get("baseSeverity") or ms[0].get("baseSeverity"), 12).upper() or None
                    break
            cid = _txt(c["id"], 24)
            out.append({"id": cid, "published": _txt(c.get("published"), 10), "summary": _txt(desc, 300),
                        "score": score, "severity": sev, "url": f"https://nvd.nist.gov/vuln/detail/{urllib.parse.quote(cid)}"})
        total = obj.get("totalResults") if isinstance(obj.get("totalResults"), int) else len(out)
        return out, total
    raise ValueError("no_normalizer")


class Fetcher:
    def __init__(self, key, keyring, run_id, guardian_url, egress, emitter=None, real_data=False,
                 transport=None, cache_dir=None, registry=None, clock=time.time, sleep=time.sleep):
        self.key, self.keyring, self.run_id, self.guardian_url = key, keyring, run_id, guardian_url
        self.reg = registry or load_registry()
        self.egress = set(egress or [])
        self.emitter, self.real_data = emitter, bool(real_data)
        self.transport = transport or https_transport
        self.cache_dir = cache_dir
        self.clock, self.sleep = clock, sleep
        self._lock = threading.Lock()
        self._robots = {}                 # host → RobotFileParser, or a reason string
        self._sent = {}                   # source → [request times]
        self.returned = {}                # (plan_id, source) → ids this fetcher returned
        self.requests = 0                 # every request that left (robots included), for tests

    # ------------------------------------------------------------ helpers
    def _ev(self, event_type, **f):
        if self.emitter is None:
            return
        try:
            self.emitter.emit(event_type, **f)
        except NoEvidence:
            raise
        except Exception:
            pass

    def _headers(self, sid, src):
        h = {"User-Agent": self.reg["user_agent"], "Accept": "application/json"}
        return h

    def _send(self, url, headers, max_bytes):
        with self._lock:
            self.requests += 1
        return self.transport(url, headers, max_bytes)

    def _robots_ok(self, host, path):
        with self._lock:
            rp = self._robots.get(host)
        if rp is None:
            st, body, why = self._send(f"https://{host}/robots.txt", {"User-Agent": self.reg["user_agent"]}, 512 * 1024)
            if st == 200 and body is not None:
                rp = urllib.robotparser.RobotFileParser()
                rp.parse(body.decode("utf-8", "replace").splitlines())
            elif st in (404, 410):
                rp = "allow_all"
            elif st in (401, 403):
                rp = "robots_disallow_all"
            else:
                rp = "robots_unavailable"
            with self._lock:
                self._robots[host] = rp
        if rp == "allow_all":
            return True, "ok"
        if isinstance(rp, str):
            return False, rp
        return (True, "ok") if rp.can_fetch(self.reg["user_agent"], f"https://{host}{path}") else (False, "robots_disallow")

    def _wait_rate(self, sid, src):
        r = src["rate"]
        n, per = int(r["requests"]), float(r["per_seconds"])
        while True:
            with self._lock:
                t = self.clock()
                q = [x for x in self._sent.get(sid, []) if t - x < per]
                if len(q) < n:
                    q.append(t)
                    self._sent[sid] = q
                    return
                wait = per - (t - q[0]) + 0.05
            self.sleep(min(wait, per))

    def _cache_get(self, url, max_age):
        if not self.cache_dir:
            return None
        p = os.path.join(self.cache_dir, hashlib.sha256(url.encode()).hexdigest() + ".json")
        try:
            with open(p, encoding="utf-8") as f:
                c = json.load(f)
            if self.clock() - c["fetched_epoch"] <= max_age:
                return c
        except Exception:
            return None
        return None

    def _cache_put(self, url, entry):
        if not self.cache_dir:
            return
        os.makedirs(self.cache_dir, mode=0o700, exist_ok=True)
        p = os.path.join(self.cache_dir, hashlib.sha256(url.encode()).hexdigest() + ".json")
        with open(p, "w", encoding="utf-8") as f:
            json.dump(entry, f)

    def _get(self, sid, params, plan_id, lookup_id, use_cache=True):
        src = self.reg["sources"].get(sid)
        if src is None:
            return {"status": "could_not_check", "reason": "source_not_in_registry"}
        meta = {"source": sid, "name": src["name"], "upstream": src["upstream"]}
        if src["host"] not in self.egress:
            return dict(meta, status="could_not_check", reason="host_not_on_egress_list")
        try:
            url = build_url(src, params)
        except ValueError as e:
            return dict(meta, status="could_not_check", reason=str(e))
        shown = url  # the key travels in a header, so the URL is safe to show
        if use_cache:
            c = self._cache_get(url, int(src["cache_max_age_s"]))
            if c:
                self._ev("lookup", source_id=sid, chunk_id=plan_id, claim_id=lookup_id, decision="cache",
                         count=len(c["records"]), body_sha256=c["body_sha256"])
                return dict(meta, status="ok", url=shown, retrieved_at=c["retrieved_at"], from_cache=True,
                            records=c["records"], total=c["total"])
        ok, why = self._robots_ok(src["host"], src["path"])
        if not ok:
            self._ev("lookup", source_id=sid, chunk_id=plan_id, claim_id=lookup_id, decision="could_not_check", reason_code=why)
            return dict(meta, status="could_not_check", reason=why, url=shown)
        self._wait_rate(sid, src)
        st, body, why = self._send(url, self._headers(sid, src), int(src["max_bytes"]))
        retrieved = now_iso()
        if st in REFUSED or body is None or st != 200:
            reason = REFUSED.get(st) or why or f"http_{st}"
            self._ev("lookup", source_id=sid, chunk_id=plan_id, claim_id=lookup_id, decision="could_not_check",
                     reason_code=reason[:48])
            return dict(meta, status="could_not_check", reason=reason, url=shown, retrieved_at=retrieved)
        bsha = hashlib.sha256(body).hexdigest()
        try:
            records, total = normalize(sid, json.loads(body.decode("utf-8")), int(src["max_records"]))
        except (ValueError, UnicodeDecodeError) as e:
            reason = str(e) if str(e) in ("unexpected_shape", "no_normalizer") else "not_json"
            self._ev("lookup", source_id=sid, chunk_id=plan_id, claim_id=lookup_id, decision="could_not_check",
                     reason_code=reason, body_sha256=bsha, body_len=len(body))
            return dict(meta, status="could_not_check", reason=reason, url=shown, retrieved_at=retrieved)
        self._cache_put(url, {"retrieved_at": retrieved, "fetched_epoch": self.clock(), "records": records,
                              "total": total, "body_sha256": bsha})
        self._ev("lookup", source_id=sid, chunk_id=plan_id, claim_id=lookup_id, decision="ok", count=len(records),
                 body_sha256=bsha, body_len=len(body))
        return dict(meta, status="ok", url=shown, retrieved_at=retrieved, from_cache=False, records=records, total=total)

    # ------------------------------------------------------------ routes
    def lookup(self, req):
        if not req.sender.startswith("helper-"):
            return 403, {"error": "helpers_only"}
        if not self.real_data:
            return 403, {"error": "real_data_off"}
        plan_id, lookup_id = req.body.get("plan_id"), req.body.get("lookup_id")
        if not (isinstance(plan_id, str) and isinstance(lookup_id, str)):
            return 400, {"error": "bad_request"}
        st, lk = signed_post(self.key, self.run_id, "guardian", self.guardian_url + "/plan/lookup",
                             {"plan_id": plan_id, "lookup_id": lookup_id}, timeout=5)
        if st != 200:
            return 403, {"error": "plan_not_approved", "reason": lk.get("error") if isinstance(lk, dict) else None}
        sid, params = lk.get("source"), lk.get("params")
        if not isinstance(sid, str) or not isinstance(params, dict):
            return 403, {"error": "plan_not_approved"}
        out = self._get(sid, params, plan_id, lookup_id)
        if out.get("status") == "ok":
            with self._lock:
                self.returned.setdefault((plan_id, sid), set()).update(r["id"] for r in out["records"])
        return 200, out

    def reread(self, req):
        if req.sender != "verifier":
            return 403, {"error": "verifier_only"}
        if not self.real_data:
            return 403, {"error": "real_data_off"}
        plan_id, sid, rid = req.body.get("plan_id"), req.body.get("source"), req.body.get("record_id")
        with self._lock:
            known = isinstance(plan_id, str) and isinstance(rid, str) and rid in self.returned.get((plan_id, sid), set())
        if not known:
            return 403, {"error": "not_a_record_this_plan_returned"}
        st, alive = signed_post(self.key, self.run_id, "guardian", self.guardian_url + "/plan/check",
                                {"plan_id": plan_id}, timeout=5)
        if st != 200 or not alive.get("ok"):
            return 403, {"error": "plan_not_approved"}
        src = self.reg["sources"][sid]
        return 200, self._get(sid, {src["reread_param"]: rid}, plan_id, "reread", use_cache=False)

    def health(self, req):
        return 200, {"ok": True, "unit": "fetcher", "real_data": self.real_data, "registry_pin": self.reg["_pin"],
                     "sources": sorted(self.reg["sources"]), "egress": sorted(self.egress)}

    def service(self, port, on_deny=None):
        routes = {("POST", "/lookup"): self.lookup, ("POST", "/reread"): self.reread, ("GET", "/health"): self.health}
        return Service("fetcher", port, self.keyring, routes, public={("GET", "/health")}, on_deny=on_deny)
