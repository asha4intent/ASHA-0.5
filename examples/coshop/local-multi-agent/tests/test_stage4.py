# ASHA 0.5.i.coshop.0.1 · tests/test_stage4.py — ASHA scoring of shortlisted products as generic chunks
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
# Run: python3 -m unittest -v tests.test_stage4   (from the repo root)
import copy
import json
import os
import random
import unittest

from common import asha_score
from helper.scoring import CHECKS, RULES, Ctx, score_part
from helper.serve import lie_score
from tests.rig import BASKET, ROOT, Web

with open(os.path.join(ROOT, "data", "feeds", "feeds.json"), encoding="utf-8") as f:
    SRC = json.load(f)["sources"]


def ctx(pid):
    mk = next(m for m in SRC if m.startswith("maker:") and pid in SRC[m]["records"])
    m = SRC[mk]["records"][pid]
    return Ctx(pid, m["type"], m, SRC["registry:devices"]["records"].get(pid), mk)


def rows(asks):
    for a in asks.values():
        for r in a["shortlist"]:
            yield a, r


class S4_Data(unittest.TestCase):
    def test_checks_are_the_62_first_pass_checks_of_build_2026_12_04_in_10_parts(self):
        self.assertEqual(len(CHECKS), 62)
        self.assertEqual({c["part"] for c in CHECKS}, set(asha_score.PARTS))
        self.assertTrue(all(c["depth"] == "first_pass" for c in CHECKS))

    def test_every_check_has_exactly_one_rule_and_every_rule_a_check(self):
        self.assertEqual(set(RULES), {c["id"] for c in CHECKS})
        for cid, r in RULES.items():
            self.assertEqual(len(set(r) & {"rule", "unknown", "na"}), 1, cid)

    def test_scores_follow_asha_depth_and_scores(self):
        self.assertEqual(asha_score.check_score("statement", {"answer": None}), 0)
        self.assertEqual(asha_score.check_score("statement", {"answer": "x", "evidence": []}), 3)
        self.assertEqual(asha_score.check_score("statement", {"answer": "x", "evidence": [{"a": 1}]}), 5)
        self.assertEqual([asha_score.check_score("verdict", {"status": s}) for s in ("pass", "partial", "fail", "UNKNOWN")], [5, 3, 1, 0])
        self.assertEqual([asha_score.check_score("invariant", {"status": s}) for s in ("Declared", "Partly declared", "Unknown")], [5, 3, 0])
        self.assertIsNone(asha_score.check_score("statement", {"na": "reason"}))

    def test_unknown_is_never_guessed_and_field_values_needs_a_person(self):
        for pid in ("P02", "P07", "P10", "P13", "P04"):
            for part in asha_score.PARTS:
                for c in score_part(part, ctx(pid))["checks"]:
                    if "unknown" in RULES[c["id"]] and c["score"] is not None:
                        self.assertEqual(c["score"], 0, (pid, c["id"]))
                        self.assertFalse(c.get("answer"), (pid, c["id"]))
            fv = score_part("field_values", ctx(pid))
            self.assertEqual(fv["score"], 0)

    def test_maker_statements_alone_never_score_above_3(self):
        for pid in ("P02", "P07", "P10", "P04"):
            for part in asha_score.PARTS:
                for c in score_part(part, ctx(pid))["checks"]:
                    if c["kind"] == "statement" and c["score"] == 5:
                        self.assertTrue(c["evidence"], (pid, c["id"]))
                        self.assertTrue(all(e["source"] == "registry:devices" for e in c["evidence"]))

    def test_a_well_answered_harm_is_a_finding_not_a_good_score(self):
        ic = score_part("info_commons", ctx("P02"))
        q2 = next(c for c in ic["checks"] if c["id"] == "IC-Q2")
        self.assertEqual(q2["score"], 5)
        self.assertTrue(q2["finding"])
        self.assertIn("IC-Q2", [f["id"] for f in asha_score.findings({"info_commons": ic})])

    def test_triggers_follow_the_checks_own_when(self):
        lock = {c["id"]: c for c in score_part("social_value", ctx("P10"))["checks"]}
        spk = {c["id"]: c for c in score_part("social_value", ctx("P11"))["checks"]}
        self.assertIsNotNone(lock["SV-T1"]["score"])          # acts in the world → G10 asked
        self.assertEqual(spk["SV-T1"].get("na"), "not triggered")   # a speaker does not act → G10 out
        self.assertEqual(lock["SV-T2"].get("na"), "not triggered")  # harm is not its function

    def test_weakest_lists_every_tied_part(self):
        t, w = asha_score.tree({"a": {"score": 0}, "b": {"score": 2}})
        self.assertEqual(w, [])     # unknown part names are ignored
        parts = {p: {"score": 1.0} for p in asha_score.PARTS}
        parts["earth"]["score"] = parts["lean_agile"]["score"] = 0.0
        t, w = asha_score.tree(parts)
        self.assertEqual(w, ["lean_agile", "earth"])
        self.assertEqual(t, 0.8)


class S4_Run(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w = Web(run_id="run-test-s4")
        cls.basket, cls.asks = cls.w.shop(BASKET)

    @classmethod
    def tearDownClass(cls):
        cls.w.close()

    def test_every_shortlisted_product_has_all_ten_parts_each_checked_by_two_different_helpers(self):
        n = 0
        for a, r in rows(self.asks):
            self.assertEqual(set(r["asha"]["parts"]), set(asha_score.PARTS))
            for p, v in r["asha"]["parts"].items():
                self.assertEqual(v["status"], "checked by two helpers and the verifier's own reading", (r["product"], p))
                self.assertEqual(len(set(v["checked_by"])), 2)
                n += 1
        self.assertGreater(n, 0)

    def test_signed_scores_are_recomputable_from_their_checks(self):
        for a, r in rows(self.asks):
            parts = r["asha"]["parts"]
            for p, v in parts.items():
                for c in v["checks"]:
                    self.assertTrue(asha_score.consistent(c["kind"], c), (r["product"], c["id"]))
                self.assertEqual(asha_score.part_score(v["checks"])[0], v["score"])
            t, w = asha_score.tree(parts)
            self.assertEqual(w, r["asha"]["weakest"])
            self.assertEqual(r["asha"]["tree"], None if r["asha"]["could_not_check"] else t)

    def test_every_citation_says_what_the_register_says(self):
        reg = SRC["registry:devices"]["records"]
        for a, r in rows(self.asks):
            for v in r["asha"]["parts"].values():
                for c in v["checks"]:
                    for e in c.get("evidence") or []:
                        self.assertEqual(reg[e["record"]][e["field"]], e["value"])

    def test_scores_are_labelled_as_not_a_rating_and_not_attested(self):
        for a, r in rows(self.asks):
            self.assertEqual(r["asha"]["attested"], "Not attested")
            self.assertEqual(r["asha"]["field_values"], "claim, not attested")
            self.assertIn("not a safety rating", r["asha"]["note"])
            self.assertEqual(r["asha"]["build"], "2026-12-04")

    def test_only_shortlisted_products_are_scored(self):
        for a in self.asks.values():
            for r in a["excluded"]:
                self.assertNotIn("asha", r)

    def test_INV14_scoring_puts_no_content_in_the_log(self):
        readable = " ".join(str(v) for l in self.w.log_lines() for k, v in l.items()
                            if k not in ("sig", "prev_hash", "body_sha256", "event_id"))
        for word in ("face templates", "Harrowgate", "maker cloud", "kWh", "registry:devices"):
            self.assertNotIn(word, readable)


class S4_Lies(unittest.TestCase):
    def setUp(self):
        self.w = Web(run_id="run-test-s4-lies")
        self.v = self.w.verifier
        self.bk = {"cache": {}}
        self.sk = {"product": "P02", "part": "social_value"}
        honest = score_part("social_value", ctx("P02"))
        self.honest = {"product": "P02", "part": "social_value", "result": honest}

    def tearDown(self):
        self.w.close()

    def test_honest_result_passes_the_verifiers_checks(self):
        self.assertTrue(self.v._score_ok(self.bk, self.sk, self.honest))

    def test_number_and_citation_lies_are_caught_by_the_verifier_itself(self):
        caught = {}
        for seed in range(60):
            r = copy.deepcopy(self.honest)
            kind = lie_score(r["result"], random.Random(seed))
            ok = self.v._score_ok(self.bk, self.sk, r)
            if kind in ("number", "citation"):
                self.assertFalse(ok, (seed, kind))
                caught[kind] = caught.get(kind, 0) + 1
        self.assertEqual(set(caught), {"number", "citation"})

    def test_a_consistent_status_lie_is_caught_by_the_second_helper(self):
        for seed in range(200):
            r = copy.deepcopy(self.honest)
            if lie_score(r["result"], random.Random(seed)) == "status":
                break
        self.assertTrue(self.v._score_ok(self.bk, self.sk, r))      # it looks fine on its own …
        self.assertNotEqual(json.dumps(r["result"], sort_keys=True),
                            json.dumps(self.honest["result"], sort_keys=True))   # … but differs from an honest helper


class S4_FaultsAndRefusals(unittest.TestCase):
    def test_fault_switch_on_scores_never_changes_an_accepted_score(self):
        w = Web(run_id="run-test-s4-fault")
        try:
            _, clean = w.shop(BASKET[:3])
            _, dirty = w.shop(BASKET[:3], fault_rate=0.5, seed=5)
            lines = w.log_lines()
            self.assertGreater(sum(1 for l in lines if l.get("reason_code") == "score_inconsistent"), 0)
            ref = {(r["product"], p): v["score"] for a, r in rows(clean) for p, v in r["asha"]["parts"].items()}
            seen = 0
            for a, r in rows(dirty):
                for p, v in r["asha"]["parts"].items():
                    if v["status"].startswith("checked by two helpers") and (r["product"], p) in ref:
                        self.assertEqual(v["score"], ref[(r["product"], p)], (r["product"], p))
                        seen += 1
            self.assertGreater(seen, 0)
        finally:
            w.close()

    def test_INV11_refused_register_gives_answers_without_evidence_never_a_retry(self):
        w = Web(run_id="run-test-s4-refuse", refuse={"registry:devices": 429})
        try:
            _, asks = w.shop([{"need": "smart speaker", "budget_usd": 230, "limits": []}])
            a = asks["item-1"]
            self.assertTrue(a["shortlist"])
            for r in a["shortlist"]:
                for p, v in r["asha"]["parts"].items():
                    self.assertEqual(v.get("register"), "refused_429", p)
                    for c in v["checks"]:
                        self.assertFalse(c.get("evidence"), (p, c["id"]))
                        if c["kind"] == "statement" and c["score"] is not None:
                            self.assertLessEqual(c["score"], 3)
        finally:
            w.close()


if __name__ == "__main__":
    unittest.main()


class S4_TwoHelpersSameLie(unittest.TestCase):
    """Found in the end-to-end run of stage 4: two helpers can tell the same consistent lie and agree."""

    def test_two_helpers_telling_the_same_lie_are_not_accepted(self):
        w = Web(run_id="run-test-s4-samelie")
        try:
            v = w.verifier
            honest = score_part("social_value", ctx("P07"))
            lie = copy.deepcopy(honest)
            c = next(x for x in lie["checks"] if x["id"] == "SV-Q3")      # UNKNOWN → pass: consistent, and false
            c["status"], c["score"] = "pass", 5
            lie["score"], lie["coverage"], lie["asked"] = asha_score.part_score(lie["checks"])
            bid, item = "btest-same", "item-1"
            v.baskets[bid] = {"cache": {}, "scoring": {item: {"draft": {"shortlist": []}, "sks": {}}}, "score_chunks": {},
                              "asks": {}, "answers": {}}
            sk = {"product": "P07", "maker": "maker:M1", "type": "AI security camera", "part": "social_value",
                  "results": [], "avoid": [], "chunks": 1, "status": "pending", "reason": None, "value": None}
            v.baskets[bid]["scoring"][item]["sks"]["P07:social_value"] = sk
            v._request_score = lambda *a: None          # do not ask the planner again in this unit test
            for h in ("helper-1", "helper-2"):
                v._check_score(bid, item, "P07:social_value",
                               {"helper": h, "chunk_id": "x", "product": "P07", "part": "social_value",
                                "status": "ok", "result": copy.deepcopy(lie)})
            self.assertEqual(sk["status"], "pending")      # not accepted
            self.assertIsNone(sk["value"])
        finally:
            w.close()


class S4_Stress(unittest.TestCase):
    def test_at_80_percent_faults_no_accepted_score_ever_differs_from_a_clean_run(self):
        w = Web(run_id="run-test-s4-stress")
        try:
            items = BASKET[:3]
            _, clean = w.shop(items)
            ref = {(r["product"], p): v["score"] for a, r in rows(clean) for p, v in r["asha"]["parts"].items()}
            accepted = could_not = 0
            for seed in (1, 2, 3):
                _, dirty = w.shop(items, fault_rate=0.8, seed=seed)
                for a, r in rows(dirty):
                    for p, v in r["asha"]["parts"].items():
                        if v["status"].startswith("checked"):
                            self.assertEqual(v["score"], ref[(r["product"], p)], (seed, r["product"], p))
                            accepted += 1
                        else:
                            could_not += 1      # an honest "could not check", never a guess
                    if r["asha"]["could_not_check"]:
                        self.assertIsNone(r["asha"]["tree"])          # never a mean over fewer parts
                        self.assertIn("could not be checked", r["asha"]["tree_note"])
            self.assertGreater(accepted, 0)
        finally:
            w.close()
