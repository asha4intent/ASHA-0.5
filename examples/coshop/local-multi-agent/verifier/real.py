# ASHA 0.5.i.coshop.0.2 · verifier/real.py — real checks: is it about this product, and did the source say it?
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""Signed routes: POST /real/expect (planner) · POST /real/result (helpers)
Page route:    POST /real/asks {session, plan_id}

1. About this product? Searches are wide (CPSC matches parts of words: "child" finds "Fairchild"), so the
   verifier matches the shopper's maker and model as whole words. Both found → match; only part → possible
   match, shown apart; neither → not about this product, counted and left out.
2. Did the source say it? (check A) Each matched record is read again by its own id, by the verifier, through
   the fetcher. Same record → kept. Different → the helper's copy was wrong: left out, and the ask says so.
   Could not read again → could not check, never a pass.
3. A second, independent source (check B) does not exist yet for these facts: CPSC is the only source of
   U.S. recalls here, and NVD the only source of published flaws. So every fact says "one source", and
   "none found" says it is one database's answer on one day, not proof.
Each product ends in exactly one ask, signed by the verifier alone."""
import re
import threading
import time

from common.client import guarded_post, signed_post
from common.emit import NoEvidence
from common.signing import canonical

TOK = re.compile(r"[a-z0-9]+")
MAX_REREADS = {"cpsc_recalls": 6, "nvd_cves": 5}
SEV_RANK = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}


def toks(s):
    return TOK.findall(str(s or "").lower())


def phrase_in(phrase, text):
    p, t = toks(phrase), toks(text)
    return bool(p) and any(t[i:i + len(p)] == p for i in range(len(t) - len(p) + 1))


def classify(sid, rec, maker, model):
    if sid == "cpsc_recalls":
        fields = [rec.get("title", "")] + [x.get("name", "") + " " + x.get("model", "") for x in rec.get("products", [])]
        maker_hit = any(phrase_in(maker, m) for m in rec.get("makers", [])) or phrase_in(maker, rec.get("title", ""))
        model_hit = any(phrase_in(model, f) for f in fields)
        if maker_hit and model_hit:
            return "match"
        return "possible" if maker_hit or model_hit else "unrelated"
    text = rec.get("summary", "")
    if phrase_in(f"{maker} {model}", text):
        return "match"
    return "possible" if phrase_in(model, text) or phrase_in(maker, text) else "unrelated"


def same(sid, a, b):
    keys = ("id", "date", "title", "products", "makers") if sid == "cpsc_recalls" else ("id", "published", "summary", "score", "severity")
    return all(a.get(k) == b.get(k) for k in keys)


class RealVerifier:
    def _rv_init(self):
        if not hasattr(self, "real"):
            self.real = {}
            self._rv_lock = threading.RLock()

    def real_expect(self, req):
        self._rv_init()
        if req.sender != "planner":
            return 403, {"error": "planner_only"}
        pid, products = req.body.get("plan_id"), req.body.get("products")
        if not isinstance(pid, str) or not isinstance(products, list):
            return 400, {"error": "bad_request"}
        with self._rv_lock:
            self.real[pid] = {"products": {p["item_id"]: p for p in products}, "asks": {}}
        return 200, {"ok": True}

    def _reread(self, pid, sid, rid):
        st, r = guarded_post(self.key, self.run_id, self.urls["guardian"] + "/decide", "fetcher",
                             self.urls["fetcher"] + "/reread", {"plan_id": pid, "source": sid, "record_id": rid}, timeout=90)
        if st != 200 or not isinstance(r, dict) or r.get("status") != "ok":
            return None, (r.get("reason") or r.get("error")) if isinstance(r, dict) else f"fetcher_{st}"
        hit = next((x for x in r.get("records", []) if x.get("id") == rid), None)
        return hit, None if hit else "record_missing_on_reread"

    def real_result(self, req):
        self._rv_init()
        if not req.sender.startswith("helper-"):
            return 403, {"error": "helpers_only"}
        b = req.body
        pid, iid, results = b.get("plan_id"), b.get("item_id"), b.get("results")
        with self._rv_lock:
            plan = self.real.get(pid)
            prod = plan["products"].get(iid) if plan else None
            if prod is None:
                return 404, {"error": "not_expected"}
            if iid in plan["asks"]:
                return 409, {"error": "already_done"}
        if not isinstance(results, list):
            return 400, {"error": "bad_results"}
        maker, model = prod["maker"], prod["model"]
        sources, facts, recalls, flaws, left_out = [], [], [], [], []
        for r in results:
            sid = r.get("source")
            if sid not in MAX_REREADS:
                continue
            src = {"source": sid, "name": r.get("name", sid), "status": r.get("status"), "reason": r.get("reason"),
                   "retrieved_at": r.get("retrieved_at"), "url": r.get("url"), "from_cache": bool(r.get("from_cache")),
                   "total": r.get("total"), "not_about_this_product": 0}
            sources.append(src)
            label = "Recalls (U.S. CPSC)" if sid == "cpsc_recalls" else "Published security flaws (NIST NVD)"
            if r.get("status") != "ok":
                facts.append({"label": label, "value": None, "verdict": "could_not_check",
                              "truth": r.get("reason") or "could_not_check", "from": [sid], "upstreams": [r.get("upstream", sid)]})
                continue
            kept = []
            for rec in (r.get("records") or []):
                kind = classify(sid, rec, maker, model)
                if kind == "unrelated":
                    src["not_about_this_product"] += 1
                    continue
                kept.append((kind, rec))
            if sid == "nvd_cves":
                kept.sort(key=lambda x: (x[0] != "match", -SEV_RANK.get(x[1].get("severity") or "", 0), -(x[1].get("score") or 0)))
            budget = MAX_REREADS[sid]
            for kind, rec in kept:
                if budget <= 0:
                    entry = dict(rec, match=kind, verdict="not_re_read", note="not read again (limit per source)")
                else:
                    budget -= 1
                    fresh, why = self._reread(pid, sid, rec["id"])
                    if fresh is None:
                        entry = dict(rec, match=kind, verdict="could_not_check", note=f"could not read again: {why}")
                    elif not same(sid, rec, fresh):
                        left_out.append({"source": sid, "id": rec["id"], "why": "a helper's copy did not match the source; left out"})
                        try:
                            self._ev("real_mismatch", chunk_id=pid, source_id=sid[:48], decision="wrong")
                        except NoEvidence:
                            pass
                        continue
                    else:
                        entry = dict(fresh, match=kind, verdict="one_source_only", note="read again from the source; no second source yet")
                (recalls if sid == "cpsc_recalls" else flaws).append(entry)
            mine = recalls if sid == "cpsc_recalls" else flaws
            exact = [e for e in mine if e["match"] == "match" and e["verdict"] == "one_source_only"]
            if sid == "cpsc_recalls":
                value = f"{len(exact)} recall{'s' if len(exact) != 1 else ''}" if exact else "none found"
            else:
                top = max(exact, key=lambda e: (SEV_RANK.get(e.get("severity") or "", 0), e.get("score") or 0), default=None)
                value = (f"{len(exact)} flaw{'s' if len(exact) != 1 else ''}, highest {top.get('severity') or 'unrated'}"
                         + (f" {top['score']}" if top and top.get("score") is not None else "")) if exact else "none found"
            unchecked = [e for e in mine if e["match"] == "match" and e["verdict"] != "one_source_only"]
            facts.append({"label": label, "value": value,
                          "verdict": "could_not_check" if unchecked and not exact else "one_source_only",
                          "truth": "", "from": [sid], "upstreams": [r.get("upstream", sid)],
                          "note": ("one database's answer on the day it was read; not proof there are none"
                                   if value == "none found" else "read again from the source; no second source yet")})
        if not sources:
            return 400, {"error": "no_known_sources"}
        all_failed = all(s["status"] != "ok" for s in sources)
        some_failed = any(f["verdict"] == "could_not_check" for f in facts)
        ask = {"kind": "real", "plan_id": pid, "item_id": iid, "maker": maker, "model": model,
               "need": f"{maker} {model}", "outcome": "could_not_check" if all_failed else ("partly_checked" if some_failed else "checked"),
               "facts": facts, "sources": sources, "recalls": recalls, "flaws": flaws, "left_out": left_out,
               "engines": {"verifier": {"asked": "code", "ran": "code", "network": "off"}},
               "notes": ["Each fact comes from one official source, read again by the verifier. A second, independent "
                         "source (such as the maker's own pages) comes in a later step.",
                         "Real data is checked here, never bought: nothing in this run can buy, sign in or pay."],
               "attested": "Not attested", "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        ask["sig"] = self.key.sign(canonical(ask))
        with self._rv_lock:
            plan["asks"][iid] = ask
        try:
            self._ev("done", chunk_id=pid, decision=ask["outcome"], count=len(recalls) + len(flaws))
        except NoEvidence:
            pass
        return 200, {"ok": True}

    def real_asks(self, req):
        self._rv_init()
        st, ok = signed_post(self.key, self.run_id, "guardian", self.urls["guardian"] + "/human/check_session",
                             {"session": req.body.get("session") or ""}, timeout=5)
        if st != 200 or not ok.get("ok"):
            return 403, {"error": "no_session"}
        with self._rv_lock:
            plan = self.real.get(req.body.get("plan_id"))
            if plan is None:
                return 404, {"error": "no_plan"}
            return 200, {"asks": [plan["asks"][i] for i in sorted(plan["asks"])],
                         "pending": len(plan["products"]) - len(plan["asks"])}

    def real_routes(self):
        return ({("POST", "/real/expect"): self.real_expect, ("POST", "/real/result"): self.real_result,
                 ("POST", "/real/asks"): self.real_asks}, {("POST", "/real/asks")})
