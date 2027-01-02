# ASHA 0.5.i.coshop.0.1 · planner/serve.py — splits the basket, hands out chunks (planner.asha.md)
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""POST /basket   page route: {session, items:[{need, budget_usd, limits:[...]}], fault_rate, seed, engines}
                 the session is checked with the guardian (launch code), then the plan is made
POST /reask    verifier only: {basket_id, chunk_id, avoid:[helpers], attempt}
The planner decides who does what, never what is true. Every item, budget and limit must come from the
shopper's words (common/vocab.py); words it cannot use are returned to the shopper as "not used"."""
import random
import threading
import uuid

from common import VERSION
from common.client import guarded_post, signed_post
from common.emit import NoEvidence
from common import ai as AI
from common.vocab import LIMITS, LIMIT_TEXT, TYPES, match_limit, match_type
from common.web import Service

STORES = ["store:A", "store:B", "store:C", "store:D"]
MAX_ITEMS, MAX_ATTEMPTS, MAX_CHUNKS = 8, 5, 120
MAX_SCORE_CHUNKS = 800   # per basket: up to 8 items x 3 products x 10 parts, each checked twice, with re-asks


from planner.real import RealPlanner  # noqa: E402


class Planner(RealPlanner):
    def __init__(self, key, keyring, urls, helpers, emitter=None, page_origin=None, ai_url=AI.OLLAMA_URL):
        self.ai_url = ai_url
        self.key, self.keyring, self.urls, self.helpers = key, keyring, urls, list(helpers)
        self.run_id, self.emitter, self.page_origin = keyring.run_id, emitter, page_origin
        self.inflight = {h: 0 for h in self.helpers}
        self.baskets = {}
        self._lock = threading.Lock()

    def _ev(self, t, requested="code", ran="code", **f):
        if self.emitter:
            self.emitter.emit(t, engine_requested=requested, engine_ran=ran, **f)

    # -------------------------------------------------------------- the plan
    def plan(self, items):
        """Pure: shopper's words → (plan items, not-used words). Raises ValueError on a bad basket."""
        if not isinstance(items, list) or not 0 < len(items) <= MAX_ITEMS:
            raise ValueError("items")
        out = []
        for i, it in enumerate(items):
            need = it.get("need")
            if not isinstance(need, str) or not 0 < len(need) <= 120:
                raise ValueError("need")
            budget = it.get("budget_usd")
            if not isinstance(budget, int) or isinstance(budget, bool) or not 0 < budget <= 10000:
                raise ValueError("budget")
            typ, unused = match_type(need)
            limits, not_used = [], list(unused)
            for l in it.get("limits", [])[:8]:
                if not isinstance(l, str) or len(l) > 80:
                    raise ValueError("limit")
                code = match_limit(l)
                if code and code not in limits:
                    limits.append(code)
                elif not code:
                    not_used.append(l)
            out.append({"item_id": f"item-{i + 1}", "need": need, "type": typ, "budget_usd": budget,
                        "limits": limits, "limits_text": [LIMIT_TEXT[c] for c in limits], "not_used": not_used,
                        "limits_raw": [l for l in it.get("limits", [])[:8] if isinstance(l, str)]})
        return out

    def engines(self, b):
        """The shopper's engine per agent; absent means code. Returns {agent: requested engine}."""
        e = b.get("engines") if isinstance(b.get("engines"), dict) else {}
        out = {"planner": e.get("planner", "code"), "verifier": e.get("verifier", "code")}
        for h in self.helpers:
            out[h] = e.get(h, e.get("helpers", "code"))
        return {k: (v if v in AI.ALL_ENGINES else "code") for k, v in out.items()}

    def ai_plan(self, items, model):
        """The AI proposes a type and limits; code keeps only what is in the shopper's own words (planner INV-06)."""
        schema = {"type": ("enum", list(TYPES)), "limits": ("list_enum", list(LIMITS))}
        failures = 0
        for it in items:
            obj, why = model.ask("Which kind of product is this, and which of the listed limit codes did the shopper ask for?",
                                 {"need": AI.clean(it["need"], 200), "limits": [AI.clean(x, 80) for x in it["limits_raw"]],
                                  "types": list(TYPES), "limit_codes": list(LIMITS)}, schema)
            if obj is None:
                it["ai"] = {"failure": why}
                failures += 1
                continue
            words_type = it["type"]                                 # what the shopper's words support
            ai_type = obj["type"] if obj["type"] == words_type else None
            kept = [c for c in (obj["limits"] or []) if c in it["limits"]]
            it["ai"] = {"proposed_type": obj["type"], "proposed_limits": obj["limits"] or [],
                        "dropped": ([obj["type"]] if obj["type"] and obj["type"] != words_type else []) +
                                   [c for c in (obj["limits"] or []) if c not in it["limits"]],
                        "missed": ([words_type] if words_type and not ai_type else []) +
                                  [c for c in it["limits"] if c not in kept]}
            it["type"], it["limits"] = ai_type, kept
            it["limits_text"] = [LIMIT_TEXT[c] for c in kept]
        return failures

    def basket(self, req):
        b = req.body
        st, ok = signed_post(self.key, self.run_id, "guardian", self.urls["guardian"] + "/human/check_session",
                             {"session": b.get("session", "")}, timeout=5)
        if st != 200 or not ok.get("ok"):
            return 403, {"error": "no_session"}
        try:
            items = self.plan(b.get("items"))
        except ValueError as e:
            return 400, {"error": f"bad_{e}"}
        engines = self.engines(b)
        model = AI.Ollama(b.get("ai_model") if isinstance(b.get("ai_model"), str) else "llama3.2:3b", self.ai_url)
        p_ran, p_reason, p_net = AI.resolve(engines["planner"], model.reachable, model.url)
        if p_ran == "ollama":
            self.ai_plan(items, model)
        for it in items:
            it.pop("limits_raw", None)
        engine_view = {"planner": {"requested": engines["planner"], "ran": p_ran, "reason": p_reason, "network": p_net}}
        rate = b.get("fault_rate", 0)
        if not isinstance(rate, (int, float)) or not 0 <= rate <= 0.9:
            return 400, {"error": "bad_fault_rate"}
        seed = b.get("seed", 0) if isinstance(b.get("seed", 0), int) else 0
        basket_id = "b" + uuid.uuid4().hex[:12]
        chunks = []
        for it in items:
            if it["type"] is None:
                continue   # nothing to look for: the verifier reports "could not find" with the unused words
            for s in STORES:
                chunks.append({"chunk_id": f"{basket_id}-{it['item_id']}-{s[-1]}", "basket_id": basket_id,
                               "item_id": it["item_id"], "kind": "find", "store": s, "type": it["type"],
                               "attempt": 1, "engine": "code"})
        if len(chunks) > MAX_CHUNKS:
            return 400, {"error": "too_many_chunks"}
        with self._lock:
            self.baskets[basket_id] = {"chunks": {c["chunk_id"]: c for c in chunks}, "rate": float(rate), "seed": seed,
                                       "engines": engines, "ai_model": model.model}
        st, _ = guarded_post(self.key, self.run_id, self.urls["guardian"] + "/decide", "verifier",
                             self.urls["verifier"] + "/expect",
                             {"basket_id": basket_id, "items": items, "chunks": [c["chunk_id"] for c in chunks],
                              "fault_rate": float(rate), "score": b.get("asha_scores", True) is not False,
                              "engines": engines, "engine_view": engine_view, "ai_model": model.model})
        if st != 200:
            return 502, {"error": "verifier_refused"}
        try:
            self._ev("plan", requested=engines["planner"], ran=p_ran, count=len(chunks), decision="ok")
            if p_ran != engines["planner"]:
                self._ev("engine", decision="fallback", reason_code=(p_reason or "fallback")[:40])
        except NoEvidence:
            return 503, {"error": "no_evidence"}
        for c in chunks:
            threading.Thread(target=self.dispatch, args=(basket_id, c["chunk_id"], []), daemon=True).start()
        return 200, {"basket_id": basket_id, "items": items, "chunks": len(chunks), "engines": engine_view}

    # -------------------------------------------------------------- dispatch
    def _pick(self, avoid):
        with self._lock:
            free = [h for h in self.helpers if h not in avoid]
            if not free:
                return None
            h = min(free, key=lambda x: (self.inflight[x], self.helpers.index(x)))
            self.inflight[h] += 1
            return h

    def _fault(self, basket, chunk):
        if basket["rate"] <= 0:
            return False
        return random.Random(f"{basket['seed']}:{chunk['chunk_id']}:{chunk['attempt']}").random() < basket["rate"]

    def dispatch(self, basket_id, chunk_id, avoid):
        """Give the chunk to the least-loaded helper not on its avoid list (planner INV-16). A helper that
        cannot finish it (busy, no evidence, refused) counts as an attempt and joins the avoid list."""
        basket = self.baskets[basket_id]
        chunk = basket["chunks"][chunk_id]
        avoid = list(avoid)
        while chunk["attempt"] <= MAX_ATTEMPTS:
            h = self._pick(avoid)
            if h is None:
                break
            body = dict(chunk, fault=self._fault(basket, chunk), engine=basket.get("engines", {}).get(h, "code"),
                        ai_model=basket.get("ai_model"))
            try:
                self._ev("dispatch", chunk_id=chunk_id, peer=h, attempt=chunk["attempt"], avoid_list_len=len(avoid))
            except NoEvidence:
                with self._lock:
                    self.inflight[h] -= 1
                break
            st, _ = guarded_post(self.key, self.run_id, self.urls["guardian"] + "/decide", h,
                                 self.urls[h] + "/chunk", body, timeout=60)
            with self._lock:
                self.inflight[h] -= 1
            if st == 200:
                return True
            avoid.append(h)
            chunk["attempt"] += 1
        guarded_post(self.key, self.run_id, self.urls["guardian"] + "/decide", "verifier",
                     self.urls["verifier"] + "/chunk_failed",
                     {"basket_id": basket_id, "chunk_id": chunk_id, "reason": "no_helper_left"})
        return False

    def reask(self, req):
        if req.sender != "verifier":
            return 403, {"error": "verifier_only"}
        b = req.body
        basket = self.baskets.get(b.get("basket_id"))
        chunk = basket["chunks"].get(b.get("chunk_id")) if basket else None
        if chunk is None:
            return 404, {"error": "no_chunk"}
        avoid = [a for a in b.get("avoid", []) if a in self.helpers]
        chunk["attempt"] = int(b.get("attempt", chunk["attempt"] + 1))
        if chunk["attempt"] > MAX_ATTEMPTS:
            return 409, {"error": "attempts_exhausted"}
        threading.Thread(target=self.dispatch, args=(b["basket_id"], chunk["chunk_id"], avoid), daemon=True).start()
        return 200, {"ok": True}

    def score(self, req):
        """From the verifier: score one ASHA part of one product. Each call is one chunk with its own avoid list."""
        if req.sender != "verifier":
            return 403, {"error": "verifier_only"}
        b = req.body
        basket = self.baskets.get(b.get("basket_id"))
        if basket is None:
            return 404, {"error": "no_basket"}
        with self._lock:
            n = basket.setdefault("score_n", 0) + 1
            if n > MAX_SCORE_CHUNKS:
                return 409, {"error": "too_many_chunks"}
            basket["score_n"] = n
        cid = f"{b['basket_id']}-{b['item_id']}-S{n}"
        basket["chunks"][cid] = {"chunk_id": cid, "basket_id": b["basket_id"], "item_id": b["item_id"], "kind": "score",
                                 "product": b["product"], "maker": b["maker"], "type": b["type"], "part": b["part"],
                                 "attempt": 1, "engine": "code"}
        avoid = [a for a in b.get("avoid", []) if a in self.helpers]
        threading.Thread(target=self.dispatch, args=(b["basket_id"], cid, avoid), daemon=True).start()
        return 200, {"chunk_id": cid}

    def health(self, req):
        with self._lock:
            return 200, {"ok": True, "unit": "planner", "inflight": dict(self.inflight), "engine": "code"}

    def service(self, port, on_deny=None):
        routes = {("POST", "/basket"): self.basket, ("POST", "/reask"): self.reask, ("POST", "/score"): self.score,
                  ("GET", "/health"): self.health}
        rroutes, rpage = self.real_routes()
        routes.update(rroutes)
        return Service("planner", port, self.keyring, routes, public={("GET", "/health")},
                       page={("POST", "/basket")} | rpage, page_origin=self.page_origin, on_deny=on_deny)
