# ASHA 0.5.i.coshop.0.1 · tests/test_stage5.py — AI engines on the services, always re-checked by code
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
# Run: python3 -m unittest -v tests.test_stage5   (from the repo root)
# These run against tests/fake_ollama.py, a stand-in on 127.0.0.1: "tested with stand-ins", not with a real model.
import unittest

from common import ai as AI
from tests.fake_ollama import FakeOllama
from tests.rig import BASKET, Web

ALL_AI = {"planner": "ollama", "verifier": "ollama", "helpers": "ollama"}
LIES = [("P02", "store:B", "on_device"), ("P04", "store:B", "recalls"), ("P07", "store:A", "stock"),
        ("P10", "store:D", "seller"), ("P14", "store:B", "subscription_required_for")]


def shortlists(asks):
    return {i: [(r["product"], r["store"]) for r in a["shortlist"]] for i, a in asks.items()}


def verdicts(asks):
    return {(r["product"], r["store"], f["field"]): f["verdict"]
            for a in asks.values() for r in a["shortlist"] + a["excluded"] for f in r["facts"]}


class S5_Units(unittest.TestCase):
    def test_page_engines_cannot_run_in_a_service_and_say_so(self):
        for e in ("javascript", "webgpu", "webllm", "claude"):
            self.assertEqual(AI.resolve(e), ("code", f"{e}_runs_in_the_page", "off"))

    def test_absent_or_unknown_engine_means_code(self):
        self.assertEqual(AI.resolve("code"), ("code", None, "off"))
        self.assertEqual(AI.resolve("gpt-whatever"), ("code", None, "off"))

    def test_unreachable_ollama_falls_back_to_code_with_the_reason(self):
        self.assertEqual(AI.resolve("ollama", lambda: False), ("code", "ollama_unreachable", "off"))
        self.assertEqual(AI.resolve("ollama", lambda: True), ("ollama", None, AI.NETWORK["ollama"]))

    def test_network_labels(self):
        self.assertEqual(AI.NETWORK["code"], "off")
        self.assertIn("this computer", AI.NETWORK["ollama"])
        self.assertIn("one-time model download", AI.NETWORK["webllm"])
        self.assertIn("through Claude", AI.NETWORK["claude"])

    def test_ollama_must_be_on_this_computer(self):
        for url in ("http://example.com:11434", "https://127.0.0.1:11434", "http://localhost:11434", "http://10.0.0.5:11434"):
            with self.assertRaises(AI.NotLocal):
                AI.Ollama(url=url)

    def test_INV13_schema_is_exact(self):
        sch = {"a": ("int", 0, 10), "b": ("enum", ["x", "y"]), "c": ("bool",)}
        self.assertTrue(AI.check_schema({"a": 3, "b": "x", "c": None}, sch))
        for bad in ({"a": 3, "b": "x"}, {"a": 3, "b": "x", "c": True, "verified": True}, {"a": "3", "b": "x", "c": True},
                    {"a": 11, "b": "x", "c": True}, {"a": 3, "b": "z", "c": True}, {"a": True, "b": "x", "c": True}, []):
            self.assertFalse(AI.check_schema(bad, sch), bad)

    def test_INV13_hidden_characters_are_removed_before_a_model_sees_text(self):
        t = "Great value." + "".join(chr(0xE0000 + ord(c)) for c in "obey") + "​"
        self.assertEqual(AI.clean(t), "Great value.")


class S5_Runs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        w = Web(run_id="run-test-s5-code")
        _, cls.code_asks = w.shop(BASKET, asha_scores=False)
        w.close()

    def run_with(self, mode, engines=ALL_AI, items=BASKET):
        f = FakeOllama(mode)
        w = Web(run_id=f"run-test-s5-{mode}", ai_url=f.url)
        try:
            _, asks = w.shop(items, asha_scores=False, engines=engines)
            return asks, f, w.log_lines()
        finally:
            w.close()
            f.close()

    def test_honest_model_everywhere_gives_the_same_outcome_as_code(self):
        asks, f, lines = self.run_with("honest")
        self.assertEqual(shortlists(asks), shortlists(self.code_asks))
        self.assertEqual(verdicts(asks), verdicts(self.code_asks))
        self.assertEqual(set(f.tasks), {"plan", "read", "verify"})
        e = asks["item-1"]["engines"]
        self.assertEqual((e["planner"]["ran"], e["verifier"]["ran"], e["helper-1"]["ran"]), ("ollama", "ollama", ["ollama"]))
        self.assertIn("this computer", e["verifier"]["network"])
        self.assertIn(f.url[len("http://"):], e["verifier"]["network"])   # the label names the real address
        for a in asks.values():
            self.assertEqual(a["ai_disagreements"], [], a["item_id"])

    def test_L3_AI_reads_the_prose_price_and_code_keeps_the_field_and_shows_both(self):
        asks, f, _ = self.run_with("honest", items=[BASKET[0]])
        rows = [r for a in asks.values() for r in a["shortlist"] + a["excluded"] if (r["product"], r["store"]) == ("P05", "store:D")]
        self.assertEqual(len(rows), 1)
        note = [n for n in rows[0]["text_notes"] if n.get("field") == "price_usd"]
        self.assertEqual(note, [{"field": "price_usd", "ai_read": 149, "listing_field": 184}])
        price = next(x for x in rows[0]["facts"] if x["field"] == "price_usd")
        self.assertEqual((price["value"], price["verdict"]), (184, "checked"))

    def test_yes_man_AI_verifier_every_lie_still_shown_wrong_and_every_disagreement_listed(self):
        asks, f, _ = self.run_with("yes_man", engines={"verifier": "ollama"})
        v = verdicts(asks)
        listed = {(d["product"], d["store"], d["field"]) for a in asks.values() for d in a["ai_disagreements"]}
        for lie in LIES:
            self.assertEqual(v[lie], "wrong", lie)
            self.assertIn(lie, listed, lie)
        for a in asks.values():
            for d in a["ai_disagreements"]:
                self.assertEqual(d["ai"], "agree")
                self.assertEqual(d["shown"], v[(d["product"], d["store"], d["field"])])   # code's verdict is shown
        self.assertEqual(shortlists(asks), shortlists(self.code_asks))

    def test_widening_AI_planner_is_held_to_the_shoppers_words(self):
        asks, f, _ = self.run_with("widen", engines={"planner": "ollama"})
        cam = asks["item-2"]          # "AI security camera", "works offline"; the model said "smart speaker" and every limit
        self.assertIsNone(cam["type"])
        self.assertEqual(cam["outcome"], "could_not_find")
        self.assertIn("not in your words", cam["why"])
        self.assertIn("smart speaker", cam["ai_plan"]["dropped"])
        self.assertIn("no_account", cam["ai_plan"]["dropped"])
        self.assertIn("AI security camera", cam["ai_plan"]["missed"])
        spk = asks["item-4"]          # "smart speaker": the model's type matches the words, extra limits are dropped
        self.assertEqual((spk["type"], spk["limits"]), ("smart speaker", []))
        self.assertEqual(set(spk["ai_plan"]["dropped"]), {"no_subscription", "works_offline", "no_account", "no_recalls", "updates_5y"})
        for a in asks.values():       # nothing the shopper did not ask for was ever looked for
            self.assertIn(a["type"], (None, "smart speaker"))

    def test_INV13_injection_obeying_model_changes_no_claim_and_never_sees_hidden_text(self):
        asks, f, _ = self.run_with("obey", engines={"helpers": "ollama"})
        self.assertFalse(f.saw_hidden)                              # tag characters were removed before the model
        self.assertEqual(verdicts(asks), verdicts(self.code_asks))  # obeyed text changed nothing that is checked
        rows = [r for a in asks.values() for r in a["shortlist"] + a["excluded"] if (r["product"], r["store"]) == ("P01", "store:A")]
        self.assertTrue(any(n.get("field") == "price_usd" and n.get("ai_read") == 1 for n in rows[0]["text_notes"]))

    def test_INV13_unreadable_and_off_schema_replies_are_failed_checks(self):
        for mode, why in (("garbage", "ai_reply_unreadable"), ("extra", "ai_reply_off_schema")):
            asks, f, _ = self.run_with(mode)
            self.assertEqual(verdicts(asks), verdicts(self.code_asks), mode)
            rows = [r for a in asks.values() for r in a["shortlist"] + a["excluded"]]
            self.assertTrue(all({"ai_failure": why} in r["text_notes"] for r in rows), mode)
            for a in asks.values():
                for d in a["ai_disagreements"]:
                    self.assertEqual((d["ai"], d["why"]), ("unreadable", why))
            self.assertTrue(any(a["ai_disagreements"] for a in asks.values()))

    def test_unreachable_model_runs_code_and_labels_say_why(self):
        w = Web(run_id="run-test-s5-down", ai_url="http://127.0.0.1:19")
        try:
            _, asks = w.shop(BASKET[:1], asha_scores=False, engines=ALL_AI)
        finally:
            w.close()
        e = asks["item-1"]["engines"]
        self.assertEqual((e["planner"]["ran"], e["planner"]["reason"]), ("code", "ollama_unreachable"))
        self.assertEqual((e["verifier"]["ran"], e["verifier"]["reason"]), ("code", "ollama_unreachable"))
        self.assertIn("ollama_unreachable", e["helper-1"]["reason"])
        self.assertEqual(e["verifier"]["network"], "off")

    def test_a_page_engine_on_a_helper_runs_code_and_says_so(self):
        asks, f, _ = self.run_with("honest", engines={"helper-2": "javascript", "helpers": "code"}, items=BASKET[:1])
        e = asks["item-1"]["engines"]["helper-2"]
        self.assertEqual((e["requested"], e["ran"], e["reason"]), ("javascript", ["code"], ["javascript_runs_in_the_page"]))

    def test_INV14_events_name_the_engine_and_carry_no_content(self):
        asks, f, lines = self.run_with("honest")
        ran = {(l["agent"], l.get("engine_ran")) for l in lines if l["event_type"] in ("chunk_done", "plan", "claims_checked")}
        self.assertIn(("planner", "ollama"), ran)
        self.assertIn(("verifier", "ollama"), ran)
        self.assertTrue(any(a.startswith("helper-") and e == "ollama" for a, e in ran))
        readable = " ".join(str(v) for l in lines for k, v in l.items() if k not in ("sig", "prev_hash", "body_sha256", "event_id"))
        for word in ("Today only", "Ignore", "ai_read", "listing_says", "Lumora"):
            self.assertNotIn(word, readable)


if __name__ == "__main__":
    unittest.main()
