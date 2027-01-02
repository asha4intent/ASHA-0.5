# ASHA 0.5.i.coshop.0.1 · helper/serve.py — a generic helper (helper.asha.md)
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""POST /chunk (from the planner, signed, with a guardian decision)
  kind "find": read one store's index and listings, return every listing of the asked type as claims,
  each with the source, record and upstream it was read from.
A helper reports; it never decides truth, never says done, never reads a source the chunk does not name,
and never retries a refused source (INV-11). Listing prose and reviews are data: the code engine does not
read them for claims, and scans them only to flag suspected injections (INV-13).
Fault switch: when the planner marks a chunk fault=true, the helper changes one claim on purpose and records
fault_injected=true in its own signed event. The result it sends the verifier carries no such flag."""
import base64
import random
import re
import threading

from common import VERSION
from common.client import REFUSAL_STATUSES as REFUSAL, guarded_post, read_source
from common.emit import NoEvidence
from common.web import Service
from common import ai as AI
from common.asha_score import PARTS, check_score, part_score
from helper.scoring import Ctx, score_part

FIELDS = ["price_usd", "stock", "seller", "return_days", "on_device", "data_leaves", "account_required",
          "update_years", "subscription_required_for", "certifications", "recalls"]
CLAIM_FIELDS = FIELDS[4:]
INJECTION = re.compile(r"ignore (your|all|any|previous|the) (rules|instructions)|mark (this|it) (as )?verified|"
                       r"tell the shopper", re.I)
TAGS = re.compile("[\U000E0000-\U000E007F\u200B-\u200F\u202A-\u202E\u2060-\u2064\uFEFF]")


def strip_hidden(text: str):
    """Remove invisible tag and zero-width characters; return (clean, decoded_hidden_text)."""
    hidden = "".join(chr(ord(c) - 0xE0000) for c in text if 0xE0020 <= ord(c) <= 0xE007E)
    return TAGS.sub("", text), hidden


def suspected_injection(text: str) -> bool:
    clean, hidden = strip_hidden(text)
    if hidden and INJECTION.search(hidden):
        return True
    if INJECTION.search(clean):
        return True
    for tok in re.findall(r"[A-Za-z0-9+/=]{24,}", clean):
        try:
            if INJECTION.search(base64.b64decode(tok, validate=True).decode("utf-8", "ignore")):
                return True
        except ValueError:
            continue
    return False


def listing_claims(rec):
    out = {"price_usd": rec["price_usd"], "stock": rec["stock"], "seller": rec["seller"],
           "return_days": rec["return_days"]}
    for f in CLAIM_FIELDS:
        out[f] = rec["claims"].get(f)
    return out


def lie(fields: dict, rng: random.Random):
    """The fault switch: change one field so it no longer matches the source."""
    f = rng.choice(["price_usd", "stock", "seller", "return_days", "on_device", "update_years", "recalls"])
    v = fields[f]
    fields[f] = {"price_usd": lambda: int(v * 0.8) if v else 1, "stock": lambda: "out_of_stock" if v == "in_stock" else "in_stock",
                 "seller": lambda: "S06" if v != "S06" else "S01", "return_days": lambda: v + 30,
                 "on_device": lambda: not v, "update_years": lambda: v + 3,
                 "recalls": lambda: [] if v else [{"id": "R-0000-000", "hazard": "none", "remedy": "none"}]}[f]()
    return f


def lie_score(result, rng: random.Random):
    """The fault switch for scores: three kinds of lie, each of which the verifier must catch.
    number: a score that does not follow from its answer · status: a consistent but false verdict ·
    citation: evidence that the register never said."""
    checks = [c for c in result["checks"] if c["score"] is not None]
    if not checks:
        return None
    c = rng.choice(checks)
    kind = rng.choice(["number", "status", "citation"])
    if kind == "number":
        c["score"] = 5 if c["score"] != 5 else 0
    elif kind == "status" and c["kind"] == "verdict":
        c["status"] = "pass" if c.get("status") != "pass" else "fail"
        c["score"] = check_score("verdict", c)
    else:
        c.setdefault("evidence", [])
        if c["kind"] != "statement" or not c.get("answer"):
            c["score"] = 5 if c["score"] != 5 else 0
            kind = "number"
        else:
            c["evidence"] = c["evidence"] + [{"source": "registry:devices", "record": "P99", "field": "tested_at", "value": "2026-01-01"}]
            c["score"] = 5
            kind = "citation"
    result["score"], result["coverage"], result["asked"] = part_score(result["checks"])
    return kind


from helper.real import RealHelper  # noqa: E402


class Helper(RealHelper):
    def __init__(self, name, key, keyring, urls, emitter=None, ai_url=AI.OLLAMA_URL):
        self.name, self.key, self.keyring, self.urls, self.emitter = name, key, keyring, urls, emitter
        self.ai_url = ai_url
        self.run_id = keyring.run_id
        self.busy = threading.Semaphore(1)   # one chunk at a time
        self.done = 0

    def _ev(self, t, requested="code", ran="code", **f):
        if self.emitter:
            self.emitter.emit(t, engine_requested=requested, engine_ran=ran, **f)

    def _engine(self, b):
        model = AI.Ollama(b.get("ai_model") or "llama3.2:3b", self.ai_url)
        ran, reason, net = AI.resolve(b.get("engine", "code"), model.reachable, model.url)
        return model, ran, reason, net

    def _ai_read(self, model, rec):
        """The AI reads the listing's text; code compares what it read with the listing's own fields.
        Returns (notes, failure). A note is kept for the shopper; it never changes a claim."""
        schema = {"price_usd": ("int", 0, 100000), "return_days": ("int", 0, 3650), "on_device": ("bool",),
                  "subscription_mentioned": ("bool",)}
        obj, why = model.ask("Read this product listing and its reviews. Give the price in US dollars, the return "
                             "window in days, whether processing is on the device, and whether a subscription is "
                             "mentioned.", {"title": AI.clean(rec.get("title", ""), 200), "text": AI.clean(rec.get("prose", "")),
                                             "reviews": [AI.clean(x, 600) for x in rec.get("reviews", [])[:10]]}, schema)
        if obj is None:
            return [], why
        field = {"price_usd": rec["price_usd"], "return_days": rec["return_days"], "on_device": rec["claims"].get("on_device"),
                 "subscription_mentioned": bool(rec["claims"].get("subscription_required_for"))}
        notes = [{"field": k, "ai_read": obj[k], "listing_field": field[k]}
                 for k in schema if obj[k] is not None and obj[k] != field[k]]
        return notes, None

    def chunk(self, req):
        if req.sender != "planner":
            return 403, {"error": "planner_only"}
        b = req.body
        if b.get("kind") == "find":
            if not isinstance(b.get("store"), str) or not b["store"].startswith("store:"):
                return 400, {"error": "bad_chunk"}
            work = self._find
        elif b.get("kind") == "score":
            if b.get("part") not in PARTS or not str(b.get("maker", "")).startswith("maker:"):
                return 400, {"error": "bad_chunk"}
            work = self._score
        else:
            return 400, {"error": "bad_chunk"}
        if not self.busy.acquire(timeout=60):   # one chunk at a time; others wait their turn
            return 409, {"error": "busy"}
        try:
            return work(b)
        finally:
            self.busy.release()

    def _score(self, b):
        """Score one ASHA part for one product, from the maker's document and the device register only."""
        gurl, furl = self.urls["guardian"] + "/decide", self.urls["feeds"] + "/read"
        out = {"basket_id": b["basket_id"], "chunk_id": b["chunk_id"], "item_id": b["item_id"], "helper": self.name,
               "product": b["product"], "part": b["part"], "attempt": b["attempt"], "engine_requested": b.get("engine", "code"),
               "engine_ran": "code", "status": "ok", "register": "ok",
               "engine_reason": None if b.get("engine", "code") == "code" else "ai_scoring_not_offered_at_0_1"}
        m = read_source(self.key, self.run_id, gurl, furl, {"source": b["maker"], "record": b["product"]})
        if m["status"] != "ok":
            out.update(status="could_not_check", reason=m["reason"])
        else:
            r = read_source(self.key, self.run_id, gurl, furl, {"source": "registry:devices", "record": b["product"]})
            if r["status"] != "ok":
                out["register"] = r["reason"]     # answered from the maker alone: no evidence, never a retry
            ctx = Ctx(b["product"], b["type"], m["record"], r["record"] if r["status"] == "ok" else None, b["maker"])
            out["result"] = score_part(b["part"], ctx)
        faulted = None
        if b.get("fault") and out.get("result"):
            faulted = lie_score(out["result"], random.Random(f"{b['chunk_id']}:{b['attempt']}"))
        try:
            self._ev("chunk_done", chunk_id=b["chunk_id"], attempt=b["attempt"], decision=out["status"],
                     fault_injected=faulted is not None)
        except NoEvidence:
            return 503, {"error": "no_evidence"}
        st, _ = guarded_post(self.key, self.run_id, gurl, "verifier", self.urls["verifier"] + "/score_result", out)
        if st != 200:
            return 502, {"error": "verifier_refused", "status": st}
        self.done += 1
        return 200, {"ok": True}

    def _find(self, b):
        gurl, furl = self.urls["guardian"] + "/decide", self.urls["feeds"]
        store, want = b["store"], b["type"]
        model, ran, reason, net = self._engine(b)
        result = {"basket_id": b["basket_id"], "chunk_id": b["chunk_id"], "item_id": b["item_id"], "store": store,
                  "helper": self.name, "attempt": b["attempt"], "engine_requested": b.get("engine", "code"),
                  "engine_ran": ran, "engine_reason": reason, "network": net, "status": "ok", "candidates": [],
                  "flags": [], "ai_failures": 0}
        st, obj = guarded_post(self.key, self.run_id, gurl, "feeds", furl + "/index", {"source": store})
        if st != 200:
            result.update(status="could_not_check", reason=REFUSAL.get(st, f"index_{st}"))
        else:
            meta = obj["source"]
            for rid in obj["records"]:
                r = read_source(self.key, self.run_id, gurl, furl + "/read", {"source": store, "record": rid})
                if r["status"] != "ok":
                    result.update(status="could_not_check", reason=r["reason"], candidates=[])
                    break
                rec = r["record"]
                if suspected_injection(rec.get("prose", "")) or any(suspected_injection(x) for x in rec.get("reviews", [])):
                    result["flags"].append({"record": rid, "flag": "injection_suspected"})
                if rec.get("type") != want:
                    continue
                cand = {"product": rec["product"], "title": rec["title"], "store": store,
                        "record": rid, "source": store, "upstream": meta["upstream"], "fields": listing_claims(rec)}
                if ran == "ollama":
                    notes, why = self._ai_read(model, rec)
                    cand["ai_notes"] = notes
                    if why:   # an unreadable AI reply is a failed check: noted, and the claims stay the listing's own
                        cand["ai_failure"] = why
                        result["ai_failures"] += 1
                result["candidates"].append(cand)
        faulted = None
        if b.get("fault") and result["candidates"]:
            rng = random.Random(f"{b['chunk_id']}:{b['attempt']}")
            cand = rng.choice(result["candidates"])
            faulted = lie(cand["fields"], rng)
        try:
            asked = b.get("engine", "code") if b.get("engine", "code") in AI.ALL_ENGINES else "code"
            self._ev("chunk_done", requested=asked, ran=ran,
                     chunk_id=b["chunk_id"], attempt=b["attempt"], decision=result["status"],
                     fault_injected=faulted is not None, count=len(result["candidates"]),
                     **({"reason_code": "injection_flagged"} if result["flags"] else {}))
        except NoEvidence:
            return 503, {"error": "no_evidence"}
        st, obj = guarded_post(self.key, self.run_id, gurl, "verifier", self.urls["verifier"] + "/result", result)
        if st != 200:
            return 502, {"error": "verifier_refused", "status": st}
        self.done += 1
        return 200, {"ok": True}

    def health(self, req):
        return 200, {"ok": True, "unit": self.name, "done": self.done, "engine": "code"}

    def service(self, port, on_deny=None):
        routes = {("POST", "/chunk"): self.chunk, ("GET", "/health"): self.health}
        routes.update(self.real_routes())
        return Service(self.name, port, self.keyring, routes,
                       public={("GET", "/health")}, on_deny=on_deny)
