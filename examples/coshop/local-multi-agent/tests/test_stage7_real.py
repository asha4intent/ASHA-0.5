# ASHA 0.5.i.coshop.0.2 · tests/test_stage7_real.py — real data: fetcher, plans, checks (stand-in replies)
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
# Run: python3 -m unittest -v tests.test_stage7_real      (no network: recorded, invented replies only)
import json
import os
import shutil
import tempfile
import unittest
import urllib.error

from common.client import guarded_post, signed_post
from common.signing import KeyRing, canonical
from fetcher import serve as F
from guardian.serve import load_policy
from tests.rig import ROOT, Web, post
from verifier.real import classify, phrase_in

FIX = os.path.join(ROOT, "tests", "fixtures", "real")
BW = {"maker": "Brightwell", "model": "Keystone 2"}
KH = {"maker": "Kestrel Home", "model": "Lumen Cam"}
OR = {"maker": "Orchard", "model": "Hub Mini"}


def calls_to(w, needle):
    return [u for u in w.transport.calls if needle in u]


class S7_Off(unittest.TestCase):
    def test_real_data_is_off_unless_turned_on_and_then_nothing_is_sent(self):
        w = Web(real=False)
        try:
            _, _, start, asks = w.real([BW])
            self.assertEqual(start[0], 200)
            a = asks["p1"]
            self.assertEqual(a["outcome"], "could_not_check")
            self.assertTrue(all(s["reason"] == "real_data_off" for s in a["sources"]))
            self.assertEqual(w.transport.calls, [])
        finally:
            w.close()

    def test_coshop_up_real_needs_the_page_and_standin_must_be_recorded_fixtures(self):
        import subprocess
        r = subprocess.run(["python3", "coshop", "up", "--real"], cwd=ROOT, capture_output=True, text=True, timeout=30)
        self.assertIn("--real needs --page", r.stdout)


class S7_Plans(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w = Web(real=True)

    @classmethod
    def tearDownClass(cls):
        cls.w.close()

    def test_nothing_is_sent_before_the_shopper_confirms_the_plan(self):
        w = self.w
        before = len(w.transport.calls)
        p, show, start, asks = w.real([BW], confirm=False)
        self.assertEqual(start, (403, {"error": "plan_not_confirmed"}))
        self.assertIsNone(asks)
        st, r = guarded_post(w.k["helper-1"], w.run_id, w.urls["guardian"] + "/decide", "fetcher", w.urls["fetcher"] + "/lookup",
                             {"plan_id": p["plan_id"], "lookup_id": "p1-cpsc-recalls"})
        self.assertEqual((st, r.get("error")), (403, "plan_not_approved"))
        self.assertEqual(len(w.transport.calls), before)

    def test_the_preview_comes_from_the_guardian_and_shows_exactly_what_is_sent(self):
        p, show, _, asks = self.w.real([BW])
        self.assertEqual(show["phrase"], "I confirm these lookups")
        sends = {r["host"]: r["sends"] for r in show["lookups"]}
        self.assertEqual(sends["www.saferproducts.gov"], {"Manufacturer": "Brightwell", "ProductName": "Keystone 2"})
        self.assertEqual(sends["services.nvd.nist.gov"], {"keywordSearch": "Brightwell Keystone 2", "keywordExactMatch": ""})

    def test_the_shopper_cannot_open_a_send_lookups_step_by_hand(self):
        st, r = post(self.w.svcs["guardian"].port, "/human/request",
                     {"session": self.w.session, "action": "send_lookups", "ref": "plan-x"})
        self.assertEqual((st, r["error"]), (400, "bad_action"))

    def test_a_helper_cannot_change_the_query_only_name_it_by_id(self):
        w = self.w
        p, _, _, _ = w.real([KH])
        before = len(w.transport.calls)
        st, r = guarded_post(w.k["helper-2"], w.run_id, w.urls["guardian"] + "/decide", "fetcher", w.urls["fetcher"] + "/lookup",
                             {"plan_id": p["plan_id"], "lookup_id": "p1-cpsc-recalls", "params": {"Manufacturer": "Other"},
                              "source": "nvd_cves"})
        self.assertEqual(st, 200)
        self.assertEqual(r["source"], "cpsc_recalls")
        for u in w.transport.calls[before:]:
            self.assertNotIn("Other", u)

    def test_only_helpers_look_up_and_only_the_verifier_rereads_ids_this_plan_returned(self):
        w = self.w
        p, _, _, _ = w.real([BW])
        st, r = guarded_post(w.k["verifier"], w.run_id, w.urls["guardian"] + "/decide", "fetcher", w.urls["fetcher"] + "/reread",
                             {"plan_id": p["plan_id"], "source": "cpsc_recalls", "record_id": "123456"})
        self.assertEqual((st, r.get("error")), (403, "not_a_record_this_plan_returned"))
        st, r = guarded_post(w.k["helper-1"], w.run_id, w.urls["guardian"] + "/decide", "fetcher", w.urls["fetcher"] + "/reread",
                             {"plan_id": p["plan_id"], "source": "cpsc_recalls", "record_id": "990001"})
        self.assertEqual(st, 403)   # helper → fetcher /reread is not in the policy

    def test_words_and_sources_are_checked_before_any_plan_exists(self):
        st, r = self.w.real_plan([{"maker": "<script>", "model": "x"}])
        self.assertEqual((st, r["error"]), (400, "bad_words"))
        st, r = self.w.real_plan([{"maker": "A" * 61, "model": "x"}])
        self.assertEqual(st, 400)
        st, r = self.w.real_plan([BW], sources=["some_store"])
        self.assertEqual((st, r["error"]), (400, "bad_sources"))

    def test_guardian_takes_only_policy_sources_and_search_parameters(self):
        w = self.w
        for bad, why in (({"source": "cpsc_recalls", "params": {"RecallTitle": "x"}}, "param_not_in_policy"),
                         ({"source": "cpsc_recalls", "params": {"RecallID": "990001"}}, "param_not_in_policy"),
                         ({"source": "shop_x", "params": {}}, "source_not_in_policy")):
            st, r = signed_post(w.k["planner"], w.run_id, "guardian", w.urls["guardian"] + "/plan/propose",
                                {"lookups": [dict(bad, lookup_id="l1", item_id="p1")]})
            self.assertEqual((st, r["error"]), (400, why))
        st, r = signed_post(w.k["helper-1"], w.run_id, "guardian", w.urls["guardian"] + "/plan/propose",
                            {"lookups": [{"lookup_id": "l1", "item_id": "p1", "source": "cpsc_recalls", "params": {}}]})
        self.assertEqual(st, 403)

    def test_a_confirmed_plan_expires(self):
        w = self.w
        p, _, _, _ = w.real([KH])
        real_clock = w.guardian.clock
        try:
            w.guardian.clock = lambda: real_clock() + 901
            st, r = signed_post(w.k["fetcher"], w.run_id, "guardian", w.urls["guardian"] + "/plan/lookup",
                                {"plan_id": p["plan_id"], "lookup_id": "p1-cpsc-recalls"})
            self.assertEqual((st, r["error"]), (403, "plan_not_confirmed"))
        finally:
            w.guardian.clock = real_clock


class S7_Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w = Web(real=True)
        cls.p, _, _, cls.asks = cls.w.real([BW, KH, OR])

    @classmethod
    def tearDownClass(cls):
        cls.w.close()

    def test_whole_words_only_wildcard_hits_are_kept_apart(self):
        self.assertFalse(phrase_in("child", "Fairchild Stroller"))
        self.assertTrue(phrase_in("Keystone 2", "Keystone 2 Smart Lock"))
        self.assertFalse(phrase_in("Keystone 2", "Keystone 20 Deadbolt"))
        r = {r["id"]: r["match"] for r in self.asks["p1"]["recalls"]}
        self.assertEqual(r, {"990001": "match", "990002": "possible"})
        self.assertEqual(self.asks["p1"]["facts"][0]["value"], "1 recall")

    def test_every_fact_says_one_source_and_none_found_is_not_proof(self):
        for a in self.asks.values():
            for f in a["facts"]:
                self.assertIn(f["verdict"], ("one_source_only", "could_not_check"))
        none = [f for f in self.asks["p2"]["facts"] if f["value"] == "none found"][0]
        self.assertIn("not proof", none["note"])

    def test_a_refusing_site_is_could_not_check_after_one_request_and_no_other_route(self):
        f = self.asks["p3"]["facts"][0]
        self.assertEqual((f["verdict"], f["truth"]), ("could_not_check", "refused_429"))
        self.assertEqual(len(calls_to(self.w, "Manufacturer=Orchard")), 1)

    def test_asks_are_signed_by_the_verifier(self):
        ring = KeyRing(self.w.run_id, "page", self.w.pubs)
        for a in self.asks.values():
            body = {k: v for k, v in a.items() if k != "sig"}
            self.assertTrue(ring.verify_detached("verifier", canonical(body), a["sig"]))

    def test_text_from_the_source_is_data_hidden_characters_removed(self):
        s = [f["summary"] for f in self.asks["p1"]["flaws"] if f["id"] == "CVE-2099-0102"][0]
        self.assertNotIn("​", s)
        self.assertFalse(any(0xE0000 <= ord(c) <= 0xE007F for c in s))
        self.assertEqual([f["verdict"] for f in self.asks["p1"]["flaws"]], ["one_source_only", "one_source_only"])

    def test_evidence_holds_no_product_words(self):
        text = json.dumps(self.w.log_lines())
        for word in ("Brightwell", "Keystone", "Kestrel", "Lumen", "Orchard", "saferproducts", "nvd.nist"):
            self.assertNotIn(word, text)

    def test_a_helper_copy_that_differs_from_the_source_is_left_out(self):
        w = self.w
        st, p = w.real_plan([BW])
        post(w.svcs["guardian"].port, "/human/confirm", {"session": w.session, "request_id": p["request_id"], "typed": p["phrase"]})
        gd = w.urls["guardian"] + "/decide"
        st, got = guarded_post(w.k["helper-1"], w.run_id, gd, "fetcher", w.urls["fetcher"] + "/lookup",
                               {"plan_id": p["plan_id"], "lookup_id": "p1-cpsc-recalls"})
        self.assertEqual(st, 200)
        guarded_post(w.k["planner"], w.run_id, gd, "verifier", w.urls["verifier"] + "/real/expect",
                     {"plan_id": p["plan_id"], "products": [dict(BW, item_id="p1")]})
        forged = dict(got, lookup_id="p1-cpsc-recalls")
        forged["records"] = [dict(got["records"][0], title="No recall here")] + got["records"][1:]
        st, _ = guarded_post(w.k["helper-1"], w.run_id, gd, "verifier", w.urls["verifier"] + "/real/result",
                             {"plan_id": p["plan_id"], "item_id": "p1", "results": [forged]})
        self.assertEqual(st, 200)
        st, a = post(w.svcs["verifier"].port, "/real/asks", {"session": w.session, "plan_id": p["plan_id"]})
        ask = a["asks"][0]
        self.assertEqual([x["id"] for x in ask["left_out"]], ["990001"])
        self.assertNotIn("990001", [r["id"] for r in ask["recalls"]])
        self.assertEqual(ask["facts"][0]["value"], "none found")


class S7_Fetcher(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def fixtures(self, robots=None, status=None):
        d = tempfile.mkdtemp(dir=self.tmp)
        shutil.copytree(FIX, d, dirs_exist_ok=True)
        if robots is not None:
            with open(os.path.join(d, "www.saferproducts.gov.robots.txt"), "w", encoding="utf-8") as f:
                f.write(robots)
        if status is not None:
            with open(os.path.join(d, "index.json"), encoding="utf-8") as f:
                idx = json.load(f)
            for k in idx:
                if "saferproducts" in k:
                    idx[k] = {"status": status}
            with open(os.path.join(d, "index.json"), "w", encoding="utf-8") as f:
                json.dump(idx, f)
        return F.standin_transport(d)

    def fetcher(self, transport, egress=("www.saferproducts.gov", "services.nvd.nist.gov"), reg=None, **kw):
        return F.Fetcher(None, None, "run-x", "http://127.0.0.1:1", list(egress), real_data=True, transport=transport,
                         registry=reg or F.load_registry(), **kw)

    def test_robots_disallow_means_no_request_to_the_api(self):
        t = self.fixtures(robots="User-agent: *\nDisallow: /RestWebServices/\n")
        out = self.fetcher(t)._get("cpsc_recalls", {"Manufacturer": "Brightwell", "ProductName": "Keystone 2"}, "plan-x", "l1")
        self.assertEqual((out["status"], out["reason"]), ("could_not_check", "robots_disallow"))
        self.assertEqual([u for u in t.calls if "RestWebServices" in u], [])

    def test_robots_that_answers_with_an_error_means_could_not_check(self):
        calls = []

        def t(url, h, m):
            calls.append(url)
            return (503, None, "http_503") if url.endswith("robots.txt") else (200, b"[]", "ok")
        out = self.fetcher(t)._get("cpsc_recalls", {"Manufacturer": "A", "ProductName": "B"}, "plan-x", "l1")
        self.assertEqual(out["reason"], "robots_unavailable")
        self.assertEqual(len(calls), 1)

    def test_refused_rate_limited_or_too_large_is_could_not_check_once(self):
        for status, reason in ((403, "refused_403"), (429, "refused_429"), (451, "refused_451")):
            t = self.fixtures(status=status)
            out = self.fetcher(t)._get("cpsc_recalls", {"Manufacturer": "Brightwell", "ProductName": "Keystone 2"}, "p", "l")
            self.assertEqual((out["status"], out["reason"]), ("could_not_check", reason))
            self.assertEqual(len([u for u in t.calls if "RestWebServices" in u]), 1)
        reg = F.load_registry()
        reg["sources"]["cpsc_recalls"]["max_bytes"] = 50
        out = self.fetcher(self.fixtures(), reg=reg)._get("cpsc_recalls", {"Manufacturer": "Brightwell", "ProductName": "Keystone 2"}, "p", "l")
        self.assertEqual(out["reason"], "too_large")

    def test_unexpected_shape_and_not_json_are_could_not_check(self):
        out = self.fetcher(self.fixtures())._get("cpsc_recalls", {"Manufacturer": "Slate", "ProductName": "Bad Reply"}, "p", "l")
        self.assertEqual(out["reason"], "unexpected_shape")

        def t(url, h, m):
            return (404, None, "http_404") if url.endswith("robots.txt") else (200, b"<html>", "ok")
        out = self.fetcher(t)._get("cpsc_recalls", {"Manufacturer": "A", "ProductName": "B"}, "p", "l")
        self.assertEqual(out["reason"], "not_json")

    def test_only_registry_parameters_and_egress_hosts(self):
        src = F.load_registry()["sources"]["cpsc_recalls"]
        with self.assertRaises(ValueError):
            F.build_url(src, {"RecallTitle": "x"})      # CPSC would return every recall for an unknown name
        with self.assertRaises(ValueError):
            F.build_url(src, {"ProductName": "x\nHost: evil"})
        out = self.fetcher(self.fixtures(), egress=["services.nvd.nist.gov"])._get(
            "cpsc_recalls", {"Manufacturer": "A", "ProductName": "B"}, "p", "l")
        self.assertEqual(out["reason"], "host_not_on_egress_list")
        self.assertTrue(F.build_url(src, {"ProductName": "x"}).startswith("https://www.saferproducts.gov/"))

    def test_redirect_to_another_host_is_refused(self):
        import urllib.request
        h = F._SameHostRedirect()
        req = urllib.request.Request("https://www.saferproducts.gov/RestWebServices/Recall?format=json")
        with self.assertRaises(urllib.error.HTTPError):
            h.redirect_request(req, None, 302, "Found", {}, "https://evil.example/x")
        with self.assertRaises(urllib.error.HTTPError):
            h.redirect_request(req, None, 302, "Found", {}, "http://www.saferproducts.gov/x")
        self.assertEqual(F.https_transport("http://www.saferproducts.gov/", {}, 10)[2], "not_https")

    def test_rate_limit_waits_and_never_sends_extra_requests(self):
        clock = [1000.0]
        waits = []

        def sleep(s):
            waits.append(s)
            clock[0] += s
        t = self.fixtures()
        f = self.fetcher(t, clock=lambda: clock[0], sleep=sleep)
        for _ in range(6):
            f._get("nvd_cves", {"keywordSearch": "Kestrel Home Lumen Cam", "keywordExactMatch": ""}, "p", "l", use_cache=False)
        self.assertEqual(len([u for u in t.calls if "cves" in u]), 6)
        self.assertEqual(len(waits), 1)
        self.assertGreaterEqual(waits[0], 29)

    def test_links_only_to_the_sources_own_sites(self):
        recs, _ = F.normalize("cpsc_recalls", [{"RecallID": 1, "URL": "https://evil.example/x", "Title": "t"},
                                               {"RecallID": 2, "URL": "https://www.cpsc.gov/Recalls/2026/x", "Title": "t"}], 10)
        self.assertEqual([r["url"] for r in recs], [None, "https://www.cpsc.gov/Recalls/2026/x"])

    def test_no_key_is_ever_sent_even_if_one_is_lying_around(self):
        os.environ["COSHOP_NVD_API_KEY"] = "secret-key-123"
        try:
            seen = []

            def t(url, h, m):
                seen.append((url, dict(h)))
                return (404, None, "http_404") if url.endswith("robots.txt") else (200, b'{"vulnerabilities": [], "totalResults": 0}', "ok")
            self.fetcher(t)._get("nvd_cves", {"keywordSearch": "A B", "keywordExactMatch": ""}, "p", "l")
            for url, h in seen:
                self.assertNotIn("apikey", {k.lower() for k in h})
                self.assertNotIn("secret-key-123", url + json.dumps(h))
        finally:
            del os.environ["COSHOP_NVD_API_KEY"]

    def test_policy_and_registry_agree(self):
        pol = load_policy(os.path.join(ROOT, "policy", "guardian.json"))
        reg = F.load_registry()
        self.assertEqual(sorted(pol["egress"]["fetcher"]), sorted({s["host"] for s in reg["sources"].values()}))
        for sid, s in reg["sources"].items():
            self.assertEqual(pol["real_sources"][sid]["host"], s["host"])
            self.assertTrue(set(pol["real_sources"][sid]["params"]) <= set(s["allowed_params"]))
            self.assertNotIn(s["reread_param"], pol["real_sources"][sid]["params"])   # plans search; only the verifier rereads by id


if __name__ == "__main__":
    unittest.main()


class S7_Platform(unittest.TestCase):
    def test_units_get_a_small_environment_with_no_secrets(self):
        from common.platform_env import child_env
        os.environ["COSHOP_NVD_API_KEY"] = "k-123"
        os.environ["SOME_TOKEN"] = "t-456"
        try:
            for unit in ("planner", "helper-1", "verifier", "guardian", "log", "feeds", "fetcher"):
                env = child_env(ROOT, unit)
                self.assertNotIn("COSHOP_NVD_API_KEY", env)
                self.assertNotIn("SOME_TOKEN", env)
            self.assertEqual(child_env(ROOT, "planner")["PYTHONUTF8"], "1")
        finally:
            del os.environ["COSHOP_NVD_API_KEY"], os.environ["SOME_TOKEN"]

    def test_stop_signals_exist_on_this_platform(self):
        from common.platform_env import stop_signals
        self.assertTrue(stop_signals())

    def test_certificate_checks_stay_on(self):
        import ssl
        ctx = F._tls()
        self.assertEqual(ctx.verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(ctx.check_hostname)
