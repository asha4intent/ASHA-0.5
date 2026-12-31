# ASHA 0.5.i.coshop.0.1 · verifier/serve.py — is it true? Owns the shortlist; the only one who says done
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""Signed routes:  POST /expect (planner) · POST /result (helpers) · POST /chunk_failed (planner)
Page routes:    POST /asks {session} · POST /answer {session, basket_id, item_id, answer}

Two checks on every claim, each by a different route than the helper's:
  A. Did the cited source really say it? The verifier re-reads the cited record itself. If not, the helper
     was wrong: the chunk goes back through the planner to a different helper, with an avoid list
     (verifier INV-18), at most 5 attempts, then "could not check".
  B. Does a source with a DIFFERENT upstream agree? (verifier INV-16)
       price, stock → ledger:prices (U5) · seller → registry:sellers (U6) · returns → the store's own policy page
       device claims → registry:devices (U4), the only party that tests devices; the maker and the
       listings repeat the maker, so they are never counted as a second source.
     agree → checked · disagree → wrong, with what the second source says · no second source →
     one source only · second source refused or missing → could not check (never a pass, verifier INV-06).
Two helpers agreeing is never proof. Two stores that copy one upstream are one source, and the ask says so.
Each item ends in exactly one ask (shortlisted, could not check, or could not find), signed by the verifier."""
import threading
import time

from common import VERSION, asha_score
from common import ai as AI
from common.client import guarded_post, read_source, signed_post
from common.emit import NoEvidence
from common.signing import canonical
from common.web import Service
from helper.scoring import Ctx, score_part
from helper.serve import FIELDS

MAX_ATTEMPTS = 5
SHORTLIST = 3
CHECK_IDS = {}
for _c in asha_score.load_checks():
    CHECK_IDS.setdefault(_c["part"], {})[_c["id"]] = _c["kind"]
PLAIN = {
    "price_usd": "price", "stock": "stock", "seller": "seller in good standing", "return_days": "return window (days)",
    "on_device": "processing on the device", "data_leaves": "data that leaves the home",
    "account_required": "account required", "update_years": "years of security updates",
    "subscription_required_for": "features that need a subscription", "certifications": "certifications",
    "recalls": "recalls",
}


def _set(v):
    return sorted(v) if isinstance(v, list) and all(isinstance(x, str) for x in v) else v


from verifier.real import RealVerifier  # noqa: E402


class Verifier(RealVerifier):
    def __init__(self, key, keyring, urls, emitter=None, page_origin=None, ai_url=AI.OLLAMA_URL):
        self.ai_url = ai_url
        self.key, self.keyring, self.urls = key, keyring, urls
        self.run_id, self.emitter, self.page_origin = keyring.run_id, emitter, page_origin
        self.baskets = {}
        self._lock = threading.RLock()

    def _ev(self, t, requested="code", ran="code", **f):
        if self.emitter:
            self.emitter.emit(t, engine_requested=requested, engine_ran=ran, **f)

    def _gp(self, receiver, path, body):
        return guarded_post(self.key, self.run_id, self.urls["guardian"] + "/decide", receiver,
                            self.urls[receiver] + path, body, timeout=30)

    def _read(self, cache, source, record):
        k = (source, record)
        if k not in cache:
            cache[k] = read_source(self.key, self.run_id, self.urls["guardian"] + "/decide",
                                   self.urls["feeds"] + "/read", {"source": source, "record": record})
        return cache[k]

    # ------------------------------------------------------------------ intake
    def expect(self, req):
        if req.sender != "planner":
            return 403, {"error": "planner_only"}
        b = req.body
        with self._lock:
            self.baskets[b["basket_id"]] = {
                "items": {it["item_id"]: it for it in b["items"]},
                "chunks": {cid: {"status": "pending", "attempt": 1, "avoid": [], "result": None,
                                 "item_id": cid.split("-")[1] + "-" + cid.split("-")[2]} for cid in b["chunks"]},
                "asks": {}, "answers": {}, "cache": {}, "fault_rate": b.get("fault_rate", 0), "started": time.time(),
                "score": b.get("score", True), "scoring": {}, "score_chunks": {},
                "engines": b.get("engines", {}), "engine_view": dict(b.get("engine_view", {})), "helper_engines": {}}
            bk = self.baskets[b["basket_id"]]
        model = AI.Ollama(b.get("ai_model") or "llama3.2:3b", self.ai_url)
        ran, reason, net = AI.resolve(bk["engines"].get("verifier", "code"), model.reachable, model.url)
        with self._lock:
            bk["ai"] = model if ran == "ollama" else None
            bk["engine_view"]["verifier"] = {"requested": bk["engines"].get("verifier", "code"), "ran": ran,
                                             "reason": reason, "network": net}
        for it in b["items"]:
            if it["type"] is None:   # nothing to look for: answer now, so no item is silently dropped (INV-09)
                self._finish_item(b["basket_id"], it["item_id"])
        return 200, {"ok": True}

    def chunk_failed(self, req):
        if req.sender != "planner":
            return 403, {"error": "planner_only"}
        bid, cid = req.body.get("basket_id"), req.body.get("chunk_id")
        sc = self.baskets.get(bid, {}).get("score_chunks", {}).get(cid)
        if sc:
            self._score_settle(bid, sc[0], sc[1], "could_not_check", req.body.get("reason", "no_helper_left"))
            return 200, {"ok": True}
        with self._lock:
            c = self.baskets.get(bid, {}).get("chunks", {}).get(cid)
            if c is None:
                return 404, {"error": "no_chunk"}
            c.update(status="could_not_check", reason=req.body.get("reason", "no_helper_left"))
        self._maybe_finish(bid, c["item_id"])
        return 200, {"ok": True}

    def result(self, req):
        r = req.body
        if not req.sender.startswith("helper-") or r.get("helper") != req.sender:
            return 403, {"error": "helper_must_sign_its_own_result"}
        bid, cid = r.get("basket_id"), r.get("chunk_id")
        with self._lock:
            bk = self.baskets.get(bid)
            c = bk["chunks"].get(cid) if bk else None
            if c is None:
                return 404, {"error": "no_chunk"}
            if c["status"] != "pending":
                return 409, {"error": "already_settled"}
        threading.Thread(target=self._check_chunk, args=(bid, cid, r), daemon=True).start()
        return 200, {"ok": True}

    # ------------------------------------------------------------------ check A: did the source say it?
    def _check_chunk(self, bid, cid, r):
        bk = self.baskets[bid]
        c = bk["chunks"][cid]
        if r.get("status") != "ok":
            # The source refused or was unreachable. Asking another helper would be a second try at the
            # same source, so it is not done (INV-11): the store is "could not check".
            with self._lock:
                c.update(status="could_not_check", reason=r.get("reason", "source_refused"))
            self._ev("chunk_settled", chunk_id=cid, decision="could_not_check", reason_code=str(r.get("reason", "refused"))[:40])
            return self._maybe_finish(bid, c["item_id"])
        wrong = []
        for cand in r.get("candidates", []):
            got = self._read(bk["cache"], cand["source"], cand["record"])
            if got["status"] != "ok" or cand["source"] != r.get("store") or got["meta"].get("upstream") != cand["upstream"]:
                wrong.append(cand["record"])
                continue
            rec = got["record"]
            truth = {"price_usd": rec["price_usd"], "stock": rec["stock"], "seller": rec["seller"],
                     "return_days": rec["return_days"], **{f: rec["claims"].get(f) for f in FIELDS[4:]}}
            if any(_set(cand["fields"].get(f)) != _set(truth[f]) for f in FIELDS) or rec["product"] != cand["product"]:
                wrong.append(cand["record"])
        if wrong:
            with self._lock:
                c["avoid"].append(r["helper"])
                c["attempt"] += 1
                attempt = c["attempt"]
            try:
                self._ev("check", chunk_id=cid, peer=r["helper"], decision="helper_wrong", count=len(wrong),
                         attempt=attempt, avoid_list_len=len(c["avoid"]))
            except NoEvidence:
                pass
            if attempt > MAX_ATTEMPTS:
                with self._lock:
                    c.update(status="could_not_check", reason="helpers_wrong_5_times")
                return self._maybe_finish(bid, c["item_id"])
            st, _ = self._gp("planner", "/reask", {"basket_id": bid, "chunk_id": cid, "avoid": c["avoid"], "attempt": attempt})
            if st != 200:
                with self._lock:
                    c.update(status="could_not_check", reason="reask_refused")
                self._maybe_finish(bid, c["item_id"])
            return
        with self._lock:
            c.update(status="ok", result=r)
            he = bk.setdefault("helper_engines", {}).setdefault(r["helper"], {"requested": r.get("engine_requested", "code"),
                                                               "ran": set(), "reasons": set(), "network": set()})
            he["ran"].add(r.get("engine_ran", "code"))
            he["network"].add(r.get("network") or AI.NETWORK["code"])
            if r.get("engine_reason"):
                he["reasons"].add(r["engine_reason"])
        try:
            self._ev("chunk_settled", chunk_id=cid, peer=r["helper"], decision="ok", count=len(r.get("candidates", [])),
                     attempt=c["attempt"])
        except NoEvidence:
            pass
        self._maybe_finish(bid, c["item_id"])

    def _maybe_finish(self, bid, item_id):
        bk = self.baskets[bid]
        with self._lock:
            mine = [c for c in bk["chunks"].values() if c["item_id"] == item_id]
            if any(c["status"] == "pending" for c in mine) or item_id in bk["asks"]:
                return
            bk["asks"][item_id] = None   # reserve: one ask per item
        self._finish_item(bid, item_id)

    # ------------------------------------------------------------------ check B: does an independent source agree?
    def _second(self, bk, cand, field):
        """(verdict, truth, second source id, upstream)."""
        letter = cand["store"][-1]
        v = cand["fields"][field]
        if field in ("price_usd", "stock"):
            src, rec_id = "ledger:prices", f"{letter}-{cand['product']}"
        elif field == "seller":
            src, rec_id = "registry:sellers", v
        elif field == "return_days":
            src, rec_id = f"policy:{letter}", "returns"
        elif field == "account_required":
            return "one_source_only", None, None, None   # no one but the maker states it
        else:
            src, rec_id = "registry:devices", cand["product"]
        got = self._read(bk["cache"], src, rec_id)
        if got["status"] != "ok":
            return "could_not_check", got["reason"], src, None
        up = got["meta"].get("upstream")
        if up == cand["upstream"]:
            return "one_source_only", None, src, up    # same upstream: one source, never two
        d = got["record"]
        if field in ("price_usd", "stock", "return_days"):
            t = d[field]
        elif field == "seller":
            return ("checked", "active", src, up) if d["status"] == "active" else ("wrong", d["status"], src, up)
        elif field == "on_device":
            t = d["on_device_tested"]
        elif field == "data_leaves":
            t = d["data_flows_observed"]
        elif field == "subscription_required_for":
            t = d["subscription_features_observed"]
        elif field == "certifications":
            ok = set(v or []) <= set(d["certifications_verified"])
            return ("checked" if ok else "wrong"), d["certifications_verified"], src, up
        elif field == "recalls":
            t = d["recalls"]
            ok = sorted(x["id"] for x in v or []) == sorted(x["id"] for x in t)
            return ("checked" if ok else "wrong"), t, src, up
        elif field == "update_years":
            end = d.get("update_end_published")
            if not end:
                return "one_source_only", None, src, up
            t = int(end[:4]) - 2026
        else:
            return "could_not_check", "unknown_field", src, up
        return ("checked" if _set(v) == _set(t) else "wrong"), t, src, up

    def _engine_view(self, bk):
        """What the shopper asked for, what actually ran, why they differ, and where data may go — per agent."""
        out = dict(bk.get("engine_view", {}))
        out.setdefault("verifier", {"requested": "code", "ran": "code", "reason": None, "network": AI.NETWORK["code"]})
        for h, e in sorted(bk.get("helper_engines", {}).items()):
            out[h] = {"requested": e["requested"], "ran": sorted(e["ran"]), "reason": sorted(e["reasons"]) or None,
                      "network": sorted(e["network"])}
        out["scoring"] = {"requested": "code", "ran": "code", "reason": None, "network": AI.NETWORK["code"]}
        return out

    AI_FIELDS = [f for f in FIELDS if f != "account_required"]

    def _ai_audit(self, bk, cand, facts):
        """When an AI is the verifier, it gives its verdict on each claim; plain code has already checked each one.
        The shown verdict is always code's. Every claim where the AI and code differ is listed for the shopper,
        and an unreadable AI reply is a failed check on every claim (verifier INV-02)."""
        model = bk.get("ai")
        if model is None:
            return []
        schema = {f: ("enum", ["agree", "disagree", "cannot_tell"]) for f in self.AI_FIELDS}
        F = {x["field"]: x for x in facts}
        def second(f):
            v = F[f]["verdict"]
            if f == "seller":   # the seller roll gives a standing, not an id
                return "active" if v == "checked" else (F[f]["truth"] if v == "wrong" else None)
            return F[f]["truth"] if v == "wrong" else (F[f]["value"] if v == "checked" else None)
        data = {f: {"listing_says": F[f]["value"], "second_source_says": second(f)} for f in self.AI_FIELDS}
        obj, why = model.ask("For each field, does the second source agree with what the listing says?", data, schema)
        code_says = {"checked": "agree", "wrong": "disagree", "one_source_only": "cannot_tell", "could_not_check": "cannot_tell"}
        out = []
        for f in self.AI_FIELDS:
            mine = code_says[F[f]["verdict"]]
            ai = "unreadable" if obj is None else obj[f]
            F[f]["ai_verdict"] = ai
            if ai != mine:
                out.append({"field": f, "label": PLAIN[f], "ai": ai, "code": mine,
                            "shown": F[f]["verdict"], "why": why or "ai_and_code_differ"})
        return out

    def _true(self, fact):
        if fact["verdict"] == "checked":
            return True, fact["value"]
        if fact["verdict"] == "wrong" and fact["field"] != "seller":
            return True, fact["truth"]
        return False, None

    def _finish_item(self, bid, item_id):
        bk = self.baskets[bid]
        it = bk["items"][item_id]
        chunks = [(cid, c) for cid, c in bk["chunks"].items() if c["item_id"] == item_id]
        unread = [{"source": f"store:{cid[-1]}", "reason": c.get("reason")} for cid, c in chunks if c["status"] != "ok"]
        cands = []
        for _, c in chunks:
            if c["status"] == "ok":
                cands += c["result"]["candidates"]
        rows, upstreams = [], {}
        for cand in cands:
            upstreams.setdefault(cand["upstream"], set()).add(cand["store"])
            facts = []
            for f in FIELDS:
                verdict, truth, src, up = self._second(bk, cand, f)
                facts.append({"field": f, "label": PLAIN[f], "value": cand["fields"][f], "verdict": verdict,
                              "truth": truth if verdict in ("wrong", "could_not_check") else None,
                              "from": [cand["store"], src] if src else [cand["store"]],
                              "upstreams": [cand["upstream"], up] if up else [cand["upstream"]]})
            ai_notes = self._ai_audit(bk, cand, facts)
            row = self._judge(it, cand, facts)
            row["text_notes"] = cand.get("ai_notes", []) + ([{"ai_failure": cand["ai_failure"]}] if cand.get("ai_failure") else [])
            row["ai_disagreements"] = ai_notes
            rows.append(row)
            ve = bk.get("engine_view", {}).get("verifier", {})
            try:
                self._ev("claims_checked", requested=ve.get("requested", "code"), ran=ve.get("ran", "code"),
                         claim_id=f"{cand['product']}-{cand['store'][-1]}",
                         count=sum(1 for x in facts if x["verdict"] == "checked"), decision="ok")
            except NoEvidence:
                pass
        good = sorted([r for r in rows if r["qualifies"]], key=lambda r: (r["price"], r["one_source"]))
        shortlist = good[:SHORTLIST]
        if it["type"] is None and (it.get("ai") or {}).get("dropped"):
            outcome, why = "could_not_find", ("The planner's AI named a kind of product that is not in your words, so nothing "
                                              "was looked for. Code as the planner's engine would plan it from your words.")
        elif it["type"] is None and (it.get("ai") or {}).get("failure"):
            outcome, why = "could_not_find", "The planner's AI gave no readable answer, so nothing was looked for."
        elif it["type"] is None:
            outcome, why = "could_not_find", "I could not tell which kind of product this is from your words."
        elif shortlist:
            outcome, why = "shortlisted", ""
        elif any(r["unknown"] for r in rows) or unread:
            outcome, why = "could_not_check", "Some facts needed for your limits or budget could not be checked."
        else:
            outcome, why = "could_not_find", "No listing met your budget and limits on checked facts."
        copies = [{"upstream": u, "stores": sorted(s), "note": f"{' and '.join(sorted(s))} copy one feed ({u}); counted as one source"}
                  for u, s in upstreams.items() if len(s) > 1]
        draft = {"v": 1, "run_id": self.run_id, "basket_id": bid, "item_id": item_id, "need": it["need"],
               "type": it["type"], "budget_usd": it["budget_usd"], "limits": it["limits_text"],
               "not_used": it["not_used"], "outcome": outcome, "why": why, "ai_plan": it.get("ai"),
               "shortlist": shortlist, "excluded": [r for r in rows if not r["qualifies"]],
               "also_qualifies": [{"product": r["product"], "title": r["title"], "store": r["store"], "price": r["price"]}
                                  for r in good[SHORTLIST:]],   # beyond the top 3: shown, never silently dropped (INV-09)
               "stores_not_read": unread, "copies": copies,
               "engines": self._engine_view(bk),
               "ai_disagreements": [dict(d, product=r["product"], store=r["store"]) for r in rows for d in r["ai_disagreements"]],
               "fault_rate": bk["fault_rate"], "test_data": True,
               "note": "Checked against local test feeds of invented products, not real stores. Nothing was bought.",
               "signed_by": "verifier"}
        if shortlist and bk.get("score", True):
            return self._start_scoring(bid, item_id, draft, it["type"])
        self._sign(bid, item_id, draft)

    def _sign(self, bid, item_id, draft):
        """The only place an ask is made: one per item, signed by the verifier alone."""
        bk = self.baskets[bid]
        ask = dict(draft, at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        ask["sig"] = self.key.sign(canonical(ask))
        with self._lock:
            bk["asks"][item_id] = ask
        try:
            self._ev("done", decision=ask["outcome"], count=len(ask["shortlist"]))
        except NoEvidence:
            pass

    # ------------------------------------------------------------------ ASHA scoring of shortlisted products
    def _start_scoring(self, bid, item_id, draft, typ):
        bk = self.baskets[bid]
        sks = {}
        for row in draft["shortlist"]:
            got = bk["cache"].get((row["store"], row["product"]))
            maker = "maker:" + got["record"]["maker"] if got and got["status"] == "ok" else None
            for part in asha_score.PARTS:
                k = f"{row['product']}:{part}"
                if k not in sks:
                    sks[k] = {"product": row["product"], "maker": maker, "type": typ, "part": part, "results": [],
                              "avoid": [], "chunks": 0, "status": "pending" if maker else "could_not_check",
                              "reason": None if maker else "maker_unknown", "value": None}
        with self._lock:
            bk.setdefault("scoring", {})[item_id] = {"draft": draft, "sks": sks}
            bk.setdefault("score_chunks", {})
        for k in sks:
            if sks[k]["status"] == "pending":
                self._request_score(bid, item_id, k)
        self._maybe_sign_scored(bid, item_id)

    def _request_score(self, bid, item_id, k):
        bk = self.baskets[bid]
        sk = bk["scoring"][item_id]["sks"][k]
        with self._lock:
            if sk["chunks"] >= MAX_ATTEMPTS:
                sk.update(status="could_not_check", reason="helpers_disagreed_or_wrong_5_times")
                done = True
            else:
                sk["chunks"] += 1
                done = False
        if done:
            return self._maybe_sign_scored(bid, item_id)
        st, r = self._gp("planner", "/score", {"basket_id": bid, "item_id": item_id, "product": sk["product"],
                                                "maker": sk["maker"], "type": sk["type"], "part": sk["part"],
                                                "avoid": sk["avoid"]})
        if st != 200:
            return self._score_settle(bid, item_id, k, "could_not_check", "planner_refused")
        with self._lock:
            bk["score_chunks"][r["chunk_id"]] = (item_id, k)

    def score_result(self, req):
        r = req.body
        if not req.sender.startswith("helper-") or r.get("helper") != req.sender:
            return 403, {"error": "helper_must_sign_its_own_result"}
        bk = self.baskets.get(r.get("basket_id"))
        sc = bk.get("score_chunks", {}).get(r.get("chunk_id")) if bk else None
        if sc is None:
            return 404, {"error": "no_chunk"}
        threading.Thread(target=self._check_score, args=(r["basket_id"], sc[0], sc[1], r), daemon=True).start()
        return 200, {"ok": True}

    def _score_ok(self, bk, sk, r):
        """Three checks, none of which runs the helper's scoring again: the score follows ASHA's own rules from
        the answer and evidence; the part score is the mean of its checks; every citation says what the register says."""
        res = r.get("result") or {}
        if r.get("product") != sk["product"] or r.get("part") != sk["part"] or res.get("part") != sk["part"]:
            return False
        kinds = CHECK_IDS[sk["part"]]
        checks = res.get("checks", [])
        if sorted(c.get("id") for c in checks) != sorted(kinds):
            return False
        for c in checks:
            if c.get("kind") != kinds[c["id"]] or not asha_score.consistent(c["kind"], c):
                return False
            for e in c.get("evidence", []) or []:
                if e.get("source") != "registry:devices" or e.get("record") != sk["product"]:
                    return False
                got = self._read(bk["cache"], "registry:devices", sk["product"])
                if got["status"] != "ok" or got["record"].get(e.get("field")) != e.get("value"):
                    return False
        score, cov, n = asha_score.part_score(checks)
        return (score, cov, n) == (res.get("score"), res.get("coverage"), res.get("asked"))

    def _check_score(self, bid, item_id, k, r):
        bk = self.baskets[bid]
        sk = bk["scoring"][item_id]["sks"][k]
        if sk["status"] != "pending":
            return
        if r.get("status") != "ok":
            return self._score_settle(bid, item_id, k, "could_not_check", str(r.get("reason", "source_refused"))[:40])
        if not self._score_ok(bk, sk, r):
            with self._lock:
                sk["avoid"].append(r["helper"])
            try:
                self._ev("check", chunk_id=r["chunk_id"], peer=r["helper"], decision="helper_wrong",
                         reason_code="score_inconsistent", avoid_list_len=len(sk["avoid"]))
            except NoEvidence:
                pass
            return self._request_score(bid, item_id, k)
        mine = canonical(r["result"])
        with self._lock:
            agree = [x for x in sk["results"] if x["helper"] != r["helper"] and canonical(x["result"]) == mine]
            sk["results"].append({"helper": r["helper"], "result": r["result"], "register": r.get("register")})
            if r["helper"] not in sk["avoid"]:
                sk["avoid"].append(r["helper"])     # the next check must come from a different helper
        if agree:
            # Two helpers agreeing is not proof: they can share a mistake, or tell the same lie. The verifier reads
            # the maker's document and the register itself, scores the part with the same published rules, and
            # accepts only when its own reading agrees too.
            own = self._own_score(bk, sk)
            if own is None:
                return self._score_settle(bid, item_id, k, "could_not_check", "verifier_could_not_read")
            if canonical(own) == mine:
                sk.update(value=r["result"], checked_by=sorted({agree[0]["helper"], r["helper"]}),
                          register=r.get("register"))
                return self._score_settle(bid, item_id, k, "checked", None)
            with self._lock:
                sk["results"] = [x for x in sk["results"] if canonical(x["result"]) != mine]   # both were wrong
            try:
                self._ev("check", chunk_id=r["chunk_id"], peer=r["helper"], decision="helpers_agreed_wrong",
                         reason_code="own_reading_differs", count=len(agree) + 1)
            except NoEvidence:
                pass
        self._request_score(bid, item_id, k)        # first result, a disagreement, or a shared mistake: ask again

    def _own_score(self, bk, sk):
        """The verifier's own reading: its own reads of the maker's document and the register (one request each,
        cached; a refused register is read as absent, exactly as a helper must), scored with the published rules."""
        m = self._read(bk["cache"], sk["maker"], sk["product"])
        if m["status"] != "ok":
            return None
        r = self._read(bk["cache"], "registry:devices", sk["product"])
        reg = r["record"] if r["status"] == "ok" else None
        return score_part(sk["part"], Ctx(sk["product"], sk["type"], m["record"], reg, sk["maker"]))

    def _score_settle(self, bid, item_id, k, status, reason):
        bk = self.baskets[bid]
        sk = bk["scoring"][item_id]["sks"][k]
        with self._lock:
            if sk["status"] == "pending":
                sk.update(status=status, reason=reason)
        try:
            self._ev("score_settled", decision=status, reason_code=(reason or "two_helpers_agree")[:40],
                     count=len(sk["results"]))
        except NoEvidence:
            pass
        self._maybe_sign_scored(bid, item_id)

    def _maybe_sign_scored(self, bid, item_id):
        bk = self.baskets[bid]
        with self._lock:
            sc = bk["scoring"][item_id]
            if sc.get("signed") or any(v["status"] == "pending" for v in sc["sks"].values()):
                return
            sc["signed"] = True
        draft = sc["draft"]
        for row in draft["shortlist"]:
            parts = {}
            for part in asha_score.PARTS:
                v = sc["sks"].get(f"{row['product']}:{part}")
                if v and v["status"] == "checked":
                    parts[part] = dict(v["value"], status="checked by two helpers and the verifier's own reading",
                                       checked_by=v["checked_by"],
                                       register=v.get("register"))
                else:
                    parts[part] = {"part": part, "score": None, "coverage": None, "asked": 0, "checks": [],
                                   "status": "could not check", "reason": v["reason"] if v else "not_scored"}
            t, weakest = asha_score.tree(parts)
            missing = [p for p, v in parts.items() if not v["status"].startswith("checked")]
            if missing:   # a mean over fewer parts is not comparable: no tree score, and say why
                t = None
            row["asha"] = {"build": asha_score.BUILD, "depth": "first_pass", "mode": "describe (test documents)",
                           "tree": t, "weakest": weakest, "could_not_check": missing,
                           "tree_note": (f"No tree score: {len(missing)} of {len(parts)} parts could not be checked."
                                         if missing else "Mean of all 10 parts."), "parts": parts, "findings": asha_score.findings(parts),
                           "field_values": "claim, not attested", "attested": "Not attested",
                           "note": asha_score.NOT_A_RATING}
        self._sign(bid, item_id, draft)

    def _judge(self, it, cand, facts):
        F = {x["field"]: x for x in facts}
        reasons, unknown = [], []
        known, price = self._true(F["price_usd"])
        if F["price_usd"]["verdict"] == "wrong":
            reasons.append(f"listing price ${F['price_usd']['value']} disagrees with the price ledger (${F['price_usd']['truth']})")
        elif not known:
            unknown.append("price")
        elif price > it["budget_usd"]:
            reasons.append(f"over budget (${price})")
        k, stock = self._true(F["stock"])
        if not k:
            unknown.append("stock")
        elif stock != "in_stock":
            reasons.append("out of stock (price ledger)" if F["stock"]["verdict"] == "wrong" else "out of stock")
        if F["seller"]["verdict"] == "wrong":
            reasons.append(f"seller {F['seller']['value']} is {F['seller']['truth']} (seller roll)")
        elif F["seller"]["verdict"] != "checked":
            unknown.append("seller")
        lim = {
            "no_subscription": ("subscription_required_for", lambda v: v == []),
            "works_offline": (None, None), "no_account": ("account_required", lambda v: v is False),
            "no_recalls": ("recalls", lambda v: v == []), "updates_5y": ("update_years", lambda v: v >= 5),
        }
        for code in it["limits"]:
            if code == "works_offline":
                k1, od = self._true(F["on_device"])
                k2, dl = self._true(F["data_leaves"])
                if not (k1 and k2):
                    unknown.append("works offline")
                elif not (od and dl == []):
                    reasons.append("data leaves the home (device register)")
                continue
            field, ok = lim[code]
            k, v = self._true(F[field])
            if not k:
                unknown.append(PLAIN[field])
            elif not ok(v):
                reasons.append(f"fails your limit: {PLAIN[field]}")
        for x in facts:   # wrong claims are always shown, even when they do not touch a limit
            if x["verdict"] == "wrong" and x["field"] not in ("price_usd", "stock", "seller"):
                reasons.append(f"listing is wrong about {x['label']}")
        return {"product": cand["product"], "title": cand["title"], "store": cand["store"],
                "price": price if known else None, "qualifies": not reasons and not unknown,
                "reasons": reasons, "unknown": unknown,
                "one_source": sum(1 for x in facts if x["verdict"] == "one_source_only"), "facts": facts}

    # ------------------------------------------------------------------ page
    def _session(self, s):
        st, ok = signed_post(self.key, self.run_id, "guardian", self.urls["guardian"] + "/human/check_session",
                             {"session": s or ""}, timeout=5)
        return st == 200 and ok.get("ok")

    def asks(self, req):
        if not self._session(req.body.get("session")):
            return 403, {"error": "no_session"}
        with self._lock:
            out, pending = [], 0
            for bid, bk in self.baskets.items():
                for iid, a in bk["asks"].items():
                    if a is not None:
                        out.append(dict(a, answer=bk["answers"].get(iid)))
                pending += sum(1 for c in bk["chunks"].values() if c["status"] == "pending")
            return 200, {"asks": out, "pending_chunks": pending}

    def answer(self, req):
        b = req.body
        if not self._session(b.get("session")):
            return 403, {"error": "no_session"}
        if b.get("answer") not in ("accept", "dismiss"):
            return 400, {"error": "bad_answer"}
        with self._lock:
            bk = self.baskets.get(b.get("basket_id"))
            if not bk or not bk["asks"].get(b.get("item_id")):
                return 404, {"error": "no_ask"}
            bk["answers"][b["item_id"]] = b["answer"]   # Accept changes nothing outside the page; buying is a separate human step
        try:
            self._ev("shopper_answer", decision=b["answer"])
        except NoEvidence:
            pass
        return 200, {"ok": True, "note": "Nothing outside this page changed."}

    def health(self, req):
        return 200, {"ok": True, "unit": "verifier", "baskets": len(self.baskets), "engine": "code"}

    def service(self, port, on_deny=None):
        routes = {("POST", "/expect"): self.expect, ("POST", "/result"): self.result,
                  ("POST", "/chunk_failed"): self.chunk_failed, ("POST", "/asks"): self.asks,
                  ("POST", "/score_result"): self.score_result,
                  ("POST", "/answer"): self.answer, ("GET", "/health"): self.health}
        rroutes, rpage = self.real_routes()
        routes.update(rroutes)
        return Service("verifier", port, self.keyring, routes, public={("GET", "/health")},
                       page={("POST", "/asks"), ("POST", "/answer")} | rpage, page_origin=self.page_origin, on_deny=on_deny)
