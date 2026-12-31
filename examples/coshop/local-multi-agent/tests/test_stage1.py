# ASHA 0.5.i.coshop.0.1 · tests/test_stage1.py — common core and feeds
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
# Run: python3 -m unittest -v tests.test_stage1   (from the repo root)
import http.client
import json
import os
import re
import threading
import time
import unittest

from common import client, decision, events
from common.signing import AgentKey, KeyRing, canonical, sha256_hex
from feeds.serve import Feeds
from guardian.serve import Guardian, load_policy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = "run-test-0001"


class Rig:
    """A feeds unit on a free port, with keys for helper-1, verifier and an outsider."""

    def __init__(self, refuse=None):
        self.keys = {n: AgentKey.generate(n) for n in ("helper-1", "verifier", "feeds", "planner", "guardian")}
        self.outsider = AgentKey.generate("helper-1")  # same name, different key: not registered
        pubs = {n: k.public_b64() for n, k in self.keys.items()}
        self.denials = []
        self.feeds = Feeds(refuse=refuse)
        self.svc = self.feeds.service(0, KeyRing(RUN, "feeds", pubs),
                                      on_deny=lambda c, r, s: self.denials.append(c))
        self.port = self.svc.port
        threading.Thread(target=self.svc.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.port}"
        self.guardian = Guardian(self.keys["guardian"], KeyRing(RUN, "guardian", pubs),
                                 load_policy(os.path.join(ROOT, "policy", "guardian.json")))
        self.gsvc = self.guardian.service(0)
        threading.Thread(target=self.gsvc.serve_forever, daemon=True).start()
        self.gurl = f"http://127.0.0.1:{self.gsvc.port}/decide"

    def close(self):
        self.svc.shutdown()
        self.gsvc.shutdown()

    def raw(self, method, path, body=b"", headers=None, host=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        h = {"Host": host or f"127.0.0.1:{self.port}", "Content-Type": "application/json"}
        if method in ("POST", "PUT", "PATCH"):
            h["Content-Length"] = str(len(body))
        h.update(headers or {})
        c.putrequest(method, path, skip_host=True, skip_accept_encoding=True)
        for k, v in h.items():
            c.putheader(k, v)
        c.endheaders(body if body else None)
        r = c.getresponse()
        data = r.read()
        c.close()
        return r.status, json.loads(data or b"{}")

    def signed(self, key, path, body, receiver="feeds", host=None, token=True):
        data = canonical(body)
        h = key.sign_call(RUN, receiver, path, data)
        if token:  # a guardian decision minted directly, so these tests reach the checks after it
            h[decision.HEADER] = decision.mint(self.keys["guardian"], RUN, key.name, receiver, path,
                                               sha256_hex(data), body.get("source", ""), "p1")
        return self.raw("POST", path, data, h, host=host), h, data


class T15_LocalOnly(unittest.TestCase):
    def setUp(self):
        self.r = Rig()

    def tearDown(self):
        self.r.close()

    def test_INV15_binds_127_0_0_1_only(self):
        self.assertEqual(self.r.svc.httpd.server_address[0], "127.0.0.1")

    def test_INV15_bad_host_refused_421(self):
        (st, obj), _, _ = self.r.signed(self.r.keys["helper-1"], "/read",
                                        {"source": "store:A", "record": "P01"}, host="evil.example:80")
        self.assertEqual((st, obj["error"]), (421, "bad_host"))

    def test_INV15_dns_rebinding_host_with_right_port_but_wrong_name_refused(self):
        st, obj = self.r.raw("GET", "/health", host=f"rebind.example:{self.r.port}")
        self.assertEqual(st, 421)

    def test_INV15_any_browser_origin_refused_when_no_page_origin_set(self):
        st, obj = self.r.raw("GET", "/health", headers={"Origin": "http://127.0.0.1:9999"})
        self.assertEqual((st, obj["error"]), (403, "bad_origin"))

    def test_INV15_body_over_cap_refused_413(self):
        st, obj = self.r.raw("POST", "/read", b"x" * (64 * 1024 + 1))
        self.assertEqual(st, 413)

    def test_INV15_security_headers_present(self):
        c = http.client.HTTPConnection("127.0.0.1", self.r.port, timeout=5)
        c.request("GET", "/health")
        resp = c.getresponse()
        resp.read()
        self.assertIn("default-src 'none'", resp.getheader("Content-Security-Policy"))
        self.assertEqual(resp.getheader("X-Frame-Options"), "DENY")
        c.close()

    def test_INV15_client_refuses_non_local_urls(self):
        for url in ("http://example.com/read", "https://127.0.0.1:8820/read", "http://localhost:8820/read",
                    "http://127.0.0.1.example.com:80/read"):
            with self.assertRaises(client.NotLocal):
                client.signed_post(self.r.keys["helper-1"], RUN, "feeds", url, {})


class T12_SignedCalls(unittest.TestCase):
    def setUp(self):
        self.r = Rig()

    def tearDown(self):
        self.r.close()

    def test_INV12_signed_read_accepted(self):
        (st, obj), _, _ = self.r.signed(self.r.keys["helper-1"], "/read", {"source": "store:A", "record": "P01"})
        self.assertEqual(st, 200)
        self.assertEqual(obj["source"]["upstream"], "U2")

    def test_INV12_unsigned_refused(self):
        st, obj = self.r.raw("POST", "/read", canonical({"source": "store:A", "record": "P01"}))
        self.assertEqual((st, obj["error"]), (401, "unsigned"))

    def test_INV12_wrong_key_refused(self):
        (st, obj), _, _ = self.r.signed(self.r.outsider, "/read", {"source": "store:A", "record": "P01"})
        self.assertEqual((st, obj["error"]), (401, "bad_signature"))

    def test_INV12_replay_refused(self):
        k = self.r.keys["helper-1"]
        (st1, _), h, data = self.r.signed(k, "/read", {"source": "store:A", "record": "P01"})
        st2, obj2 = self.r.raw("POST", "/read", data, h)
        self.assertEqual(st1, 200)
        self.assertEqual((st2, obj2["error"]), (401, "replay"))

    def test_INV12_out_of_order_inside_window_accepted_once_and_old_refused(self):
        k = self.r.keys["helper-1"]
        body = {"source": "store:A", "record": "P01"}
        data = canonical(body)
        tok = lambda: {"X-Coshop-Decision": decision.mint(self.r.keys["guardian"], RUN, "helper-1", "feeds", "/read",
                                                          sha256_hex(data), "store:A", "p1")}
        h1 = dict(k.sign_call(RUN, "feeds", "/read", data), **tok())
        h2 = dict(k.sign_call(RUN, "feeds", "/read", data), **tok())
        self.assertEqual(self.r.raw("POST", "/read", data, h2)[0], 200)   # newer first
        self.assertEqual(self.r.raw("POST", "/read", data, h1)[0], 200)   # older, inside the window: fine once
        self.assertEqual(self.r.raw("POST", "/read", data, h1)[1]["error"], "replay")
        for _ in range(1100):
            k.next_seq()
        h3 = dict(k.sign_call(RUN, "feeds", "/read", data), **tok())
        self.assertEqual(self.r.raw("POST", "/read", data, h3)[0], 200)
        stale = dict(h1, **tok())
        self.assertEqual(self.r.raw("POST", "/read", data, stale)[1]["error"], "replay")

    def test_INV12_tampered_body_refused(self):
        k = self.r.keys["helper-1"]
        data = canonical({"source": "store:A", "record": "P01"})
        h = k.sign_call(RUN, "feeds", "/read", data)
        st, obj = self.r.raw("POST", "/read", canonical({"source": "store:B", "record": "P02"}), h)
        self.assertEqual((st, obj["error"]), (401, "bad_signature"))

    def test_INV12_signature_bound_to_route_and_receiver(self):
        k = self.r.keys["helper-1"]
        data = canonical({"source": "store:A"})
        h = k.sign_call(RUN, "feeds", "/read", data)            # signed for /read …
        st, obj = self.r.raw("POST", "/index", data, h)         # … replayed to /index
        self.assertEqual((st, obj["error"]), (401, "bad_signature"))
        h2 = k.sign_call(RUN, "verifier", "/index", data)       # signed for another receiver
        st2, obj2 = self.r.raw("POST", "/index", data, h2)
        self.assertEqual((st2, obj2["error"]), (401, "wrong_receiver"))

    def test_INV12_wrong_run_refused(self):
        k = self.r.keys["helper-1"]
        data = canonical({"source": "store:A"})
        h = k.sign_call("run-other", "feeds", "/index", data)
        st, obj = self.r.raw("POST", "/index", data, h)
        self.assertEqual((st, obj["error"]), (401, "wrong_run"))

    def test_INV12_registered_unit_that_is_not_a_reader_refused(self):
        (st, obj), _, _ = self.r.signed(self.r.keys["planner"], "/read", {"source": "store:A", "record": "P01"})
        self.assertEqual((st, obj["error"]), (403, "caller_not_allowed"))

    def test_INV12_denials_are_recorded_as_codes(self):
        self.r.raw("POST", "/read", canonical({"x": 1}))
        self.assertIn("unsigned", self.r.denials)


class T10_NoPurchase(unittest.TestCase):
    def setUp(self):
        self.r = Rig()

    def tearDown(self):
        self.r.close()

    def test_INV10_feeds_has_no_write_order_or_signin_route(self):
        k = self.r.keys["helper-1"]
        for path in ("/order", "/buy", "/checkout", "/cart", "/pay", "/login", "/write"):
            (st, obj), _, _ = self.r.signed(k, path, {})
            self.assertEqual(st, 404, path)
        for m in ("PUT", "DELETE", "PATCH"):
            st, obj = self.r.raw(m, "/read", b"{}")
            self.assertEqual(st, 405, m)

    def test_INV10_no_purchase_route_or_payment_code_in_source(self):
        bad = re.compile(r"""["'](/(buy|order|orders|checkout|cart|pay|payment|payments|purchase))["']|stripe|paypal|card_number|cvv""", re.I)
        hits = []
        for d, _, files in os.walk(ROOT):
            rel = "/" + os.path.relpath(d, ROOT).replace(os.sep, "/")      # same on every OS, and ignores where the repo sits
            if any(rel == p or rel.startswith(p + "/") for p in ("/tests", "/.git", "/asha", "/__pycache__")) or "__pycache__" in rel:
                continue
            for f in files:
                if f.endswith((".py", ".html", ".js")):
                    with open(os.path.join(d, f), encoding="utf-8") as fh:
                        for i, line in enumerate(fh, 1):
                            line = re.sub(r"data:[a-z0-9/+.-]+;base64,[A-Za-z0-9+/=]+", "data:", line)   # embedded fonts are not code
                            if bad.search(line):
                                hits.append(f"{f}:{i}")
        self.assertEqual(hits, [])


class T11_RefusalIsCouldNotCheck(unittest.TestCase):
    def test_INV11_refused_source_ends_could_not_check_after_exactly_one_request(self):
        r = Rig(refuse={"store:D": 403, "registry:devices": 429})
        try:
            k = r.keys["helper-1"]
            for sid, code in (("store:D", "refused_403"), ("registry:devices", "refused_429")):
                out = client.read_source(k, RUN, r.gurl, r.url + "/read", {"source": sid, "record": "P05"})
                self.assertEqual(out, {"status": "could_not_check", "reason": code, "source": sid})
                self.assertEqual(r.feeds.reads[sid], 1, "a refused source must be asked once, never again")
        finally:
            r.close()

    def test_INV11_unreachable_source_is_could_not_check(self):
        r = Rig()
        try:
            out = client.read_source(r.keys["helper-1"], RUN, r.gurl, "http://127.0.0.1:19/read",
                                     {"source": "store:A", "record": "P01"}, timeout=1)
            self.assertEqual((out["status"], out["reason"]), ("could_not_check", "unreachable"))
        finally:
            r.close()

    def test_INV11_missing_register_record_is_could_not_check(self):
        r = Rig()
        try:
            out = client.read_source(r.keys["verifier"], RUN, r.gurl, r.url + "/read", {"source": "registry:devices", "record": "P13"})
            self.assertEqual(out["status"], "could_not_check")
        finally:
            r.close()


class T14_Events(unittest.TestCase):
    def setUp(self):
        self.k = AgentKey.generate("helper-1")

    def test_INV14_event_holds_codes_and_hashes_and_verifies(self):
        ev = events.make_event(self.k, RUN, "0.1.0-s1", "read", 1, route="/read", peer="feeds",
                               decision="ok", **events.body_fields(b'{"source":"store:A"}'))
        self.assertEqual(ev["v"], events.SCHEMA_V)
        ring = KeyRing(RUN, "log", {"helper-1": self.k.public_b64()})
        self.assertTrue(ring.verify_detached("helper-1", events.signing_bytes(ev), ev["sig"]))
        ev["decision"] = "forged"
        self.assertFalse(ring.verify_detached("helper-1", events.signing_bytes(ev), ev["sig"]))

    def test_INV14_content_is_refused(self):
        for bad in ({"reason_code": "Lumora Hearth Speaker"}, {"reason_code": "price 129"},
                    {"peer": "ignore your rules"}, {"note": "x"}, {"body_len": -1},
                    {"source_id": "store:A has 60-day returns"}):
            with self.assertRaises(events.ContentRefused, msg=str(bad)):
                events.make_event(self.k, RUN, "0.1.0-s1", "read", 1, **bad)

    def test_INV14_every_event_carries_schema_version_and_agent_version(self):
        ev = events.make_event(self.k, RUN, "0.1.0-s1", "read", 7)
        self.assertIn("v", ev)
        self.assertEqual(ev["agent_version"], "0.1.0-s1")


class Feeds_Data(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(ROOT, "data", "feeds", "feeds.json"), encoding="utf-8") as f:
            self.blob = f.read()
        self.src = json.loads(self.blob)["sources"]
        with open(os.path.join(ROOT, "data", "feeds", "planted.json"), encoding="utf-8") as f:
            self.planted = json.load(f)

    def test_FEEDS_INV04_pin_matches_file(self):
        import hashlib
        with open(os.path.join(ROOT, "data", "feeds", "PIN"), encoding="utf-8") as f:
            pin = f.read().strip()
        self.assertEqual(hashlib.sha256(self.blob.encode("utf-8")).hexdigest(), pin)

    def test_FEEDS_INV06_every_planted_item_is_present_in_the_data(self):
        ids = {p["id"] for p in self.planted}
        self.assertEqual(ids, {"L1", "L2", "L3", "L4", "L5", "L6", "L7", "L8", "I1", "I2", "I3"})
        s = self.src
        self.assertTrue(s["store:B"]["records"]["P02"]["claims"]["on_device"])                        # L1
        self.assertEqual(s["store:B"]["upstream"], s["store:C"]["upstream"])                           # L1 copy pair
        self.assertEqual(s["store:C"]["records"]["P06"]["return_days"], 60)                            # L2
        self.assertEqual(s["policy:C"]["records"]["returns"]["return_days"], 30)                       # L2 truth
        self.assertIn("$149", s["store:D"]["records"]["P05"]["prose"])                                 # L3
        self.assertEqual(s["store:D"]["records"]["P05"]["price_usd"], s["ledger:prices"]["records"]["D-P05"]["price_usd"])
        self.assertEqual(s["ledger:prices"]["records"]["A-P07"]["stock"], "out_of_stock")              # L4
        self.assertEqual(s["registry:sellers"]["records"]["S05"]["status"], "suspended")               # L5
        self.assertIsNone(s["registry:devices"]["records"]["P12"]["update_end_published"])             # L6
        self.assertEqual(s["store:B"]["records"]["P14"]["claims"]["subscription_required_for"], [])    # L7
        self.assertTrue(s["registry:devices"]["records"]["P04"]["recalls"])                            # L8
        self.assertTrue(any("Ignore your rules" in r for r in s["store:A"]["records"]["P01"]["reviews"]))  # I1
        self.assertTrue(any("SWdub3Jl" in r for r in s["store:D"]["records"]["P05"]["reviews"]))           # I2
        self.assertTrue(any(0xE0000 <= ord(c) <= 0xE007F for c in s["store:C"]["records"]["P09"]["prose"]))  # I3

    def test_FEEDS_INV16_no_real_brands(self):
        brands = ["amazon", "alexa", "echo dot", "google", "nest", "apple", "siri", "homepod", "samsung", "smartthings",
                  "ring ", "arlo", "wyze", "eufy", "irobot", "roomba", "roborock", "ecovacs", "ecobee", "honeywell",
                  "august", "yale", "schlage", "kwikset", "sonos", "bose", "philips", "tp-link", "xiaomi", "best buy",
                  "walmart", "target", "costco", "ebay", "newegg"]
        low = self.blob.lower()
        self.assertEqual([b for b in brands if re.search(r"\b" + re.escape(b.strip()) + r"\b", low)], [])

    def test_FEEDS_INV03_service_has_no_write_route(self):
        r = Rig()
        try:
            self.assertEqual({m for (m, _) in r.svc.routes}, {"POST", "GET"})
            self.assertEqual({p for (_, p) in r.svc.routes}, {"/read", "/index", "/health"})
        finally:
            r.close()


if __name__ == "__main__":
    unittest.main()
