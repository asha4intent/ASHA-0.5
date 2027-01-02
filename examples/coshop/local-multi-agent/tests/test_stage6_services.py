# ASHA 0.5.i.coshop.0.1 · tests/test_stage6_services.py — the services' side of the dashboard page
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
# Run: python3 -m unittest -v tests.test_stage6_services   (from the repo root)
import http.client
import json
import os
import socket
import tempfile
import threading
import unittest

from common.signing import AgentKey, KeyRing
from common.web import Service
from log.serve import Log
from page import serve as page_serve
from tests.rig import BASKET, Web

PAGE = "http://127.0.0.1:8800"


def call(port, method, path, body=None, headers=None):
    h = {"Host": f"127.0.0.1:{port}"}
    h.update(headers or {})
    data = json.dumps(body).encode() if body is not None else None
    if data is not None:
        h["Content-Type"] = "application/json"
    for attempt in range(3):
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        try:
            c.request(method, path, body=data, headers=h)
            r = c.getresponse()
            raw = r.read()
            return r.status, dict(r.getheaders()), raw
        except (ConnectionAbortedError, ConnectionResetError):
            # Windows can drop the connection when the server refuses a request and closes without reading its body
            # (here a 405 on POST). The refusal is the point of the test, so ask again; a third failure is a real one.
            if attempt == 2:
                raise
        finally:
            c.close()


class S6_Preflight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ring = KeyRing("run-test", "x", {})
        routes = {("POST", "/basket"): lambda req: (200, {"ok": True}), ("POST", "/reask"): lambda req: (200, {})}
        cls.svc = Service("x", 0, ring, routes, page={("POST", "/basket")}, page_origin=PAGE)
        threading.Thread(target=cls.svc.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.svc.shutdown()

    def pre(self, path, origin=PAGE, method="POST", hdrs="content-type"):
        h = {"Origin": origin, "Access-Control-Request-Method": method}
        if hdrs:
            h["Access-Control-Request-Headers"] = hdrs
        return call(self.svc.port, "OPTIONS", path, headers=h)

    def test_page_route_preflight_from_the_page_is_allowed_for_post_and_content_type_only(self):
        st, h, _ = self.pre("/basket")
        self.assertEqual(st, 204)
        self.assertEqual(h["Access-Control-Allow-Origin"], PAGE)
        self.assertEqual(h["Access-Control-Allow-Methods"], "POST")
        self.assertEqual(h["Access-Control-Allow-Headers"], "Content-Type")

    def test_preflight_refused_for_another_origin_a_signed_route_another_method_or_extra_headers(self):
        self.assertEqual(self.pre("/basket", origin="http://evil.test")[0], 403)
        self.assertEqual(self.pre("/basket", origin="null")[0], 403)
        self.assertEqual(self.pre("/reask")[0], 403)
        self.assertEqual(self.pre("/basket", method="DELETE")[0], 403)
        self.assertEqual(self.pre("/basket", hdrs="content-type,x-coshop-sig")[0], 403)

    def test_preflight_with_a_foreign_host_is_421(self):
        st, _, _ = call(self.svc.port, "OPTIONS", "/basket",
                        headers={"Host": "evil.test", "Origin": PAGE, "Access-Control-Request-Method": "POST"})
        self.assertEqual(st, 421)


class S6_Tail(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.web = None

    def test_tail_needs_a_live_session_and_returns_hash_only_fields_without_signatures(self):
        web = Web()
        try:
            web.shop(BASKET[:1])
            log = web.log
            live = {"good"}
            log.session_check = lambda s: s in live
            svc = log.service(0, page_origin=PAGE)
            threading.Thread(target=svc.serve_forever, daemon=True).start()
            try:
                st, _, raw = call(svc.port, "POST", "/tail", {"session": "bad", "after": 0}, {"Origin": PAGE})
                self.assertEqual(st, 403)
                st, _, raw = call(svc.port, "POST", "/tail", {"session": "good", "after": 0}, {"Origin": "http://evil.test"})
                self.assertEqual(st, 403)
                st, _, raw = call(svc.port, "POST", "/tail", {"session": "good", "after": -1}, {"Origin": PAGE})
                self.assertEqual(st, 400)
                st, _, raw = call(svc.port, "POST", "/tail", {"session": "good", "after": 0}, {"Origin": PAGE})
                self.assertEqual(st, 200)
                d = json.loads(raw)
                self.assertTrue(d["events"])
                self.assertEqual([e["line"] for e in d["events"]], list(range(1, len(d["events"]) + 1)))
                for e in d["events"]:
                    self.assertNotIn("sig", e)
                st, _, raw = call(svc.port, "POST", "/tail", {"session": "good", "after": 3}, {"Origin": PAGE})
                self.assertEqual(json.loads(raw)["events"][0]["line"], 4)
                st, _, raw = call(svc.port, "POST", "/tail", {"session": "good", "after": 10**9}, {"Origin": PAGE})
                self.assertEqual(json.loads(raw)["events"], [])
            finally:
                svc.shutdown()
        finally:
            web.close()

    def test_absent_session_check_means_tail_always_refuses(self):
        ring = KeyRing("run-test", "log", {})
        log = Log(os.path.join(self.tmp, "x.jsonl"), ring)
        svc = log.service(0, page_origin=PAGE)
        threading.Thread(target=svc.serve_forever, daemon=True).start()
        try:
            st, _, _ = call(svc.port, "POST", "/tail", {"session": "anything", "after": 0}, {"Origin": PAGE})
            self.assertEqual(st, 403)
        finally:
            svc.shutdown()

    def test_without_a_page_origin_every_page_route_refuses(self):
        ring = KeyRing("run-test", "log", {})
        log = Log(os.path.join(self.tmp, "y.jsonl"), ring, session_check=lambda s: True)
        svc = log.service(0)   # no --page: page_origin absent
        threading.Thread(target=svc.serve_forever, daemon=True).start()
        try:
            st, _, _ = call(svc.port, "POST", "/tail", {"session": "x", "after": 0}, {"Origin": PAGE})
            self.assertEqual(st, 403)
            st, _, _ = call(svc.port, "POST", "/tail", {"session": "x", "after": 0})
            self.assertEqual(st, 403)
        finally:
            svc.shutdown()


class S6_PageServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        cls.port = s.getsockname()[1]
        s.close()
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        topo = {"units": {u: {"port": 9000 + i} for i, u in enumerate(page_serve.PAGE_UNITS + ("feeds", "helper-1"))}}
        cls.httpd = page_serve.start(cls.port, topo, root)

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def test_serves_the_page_and_ports_only(self):
        st, h, raw = call(self.port, "GET", "/")
        self.assertEqual(st, 200)
        self.assertIn(b"Content-Security-Policy", raw)
        self.assertEqual(h["X-Frame-Options"], "DENY")
        st, _, raw = call(self.port, "GET", "/topology.json")
        self.assertEqual(set(json.loads(raw)["ports"]), set(page_serve.PAGE_UNITS))   # no feeds or helper ports

    def test_nothing_else(self):
        for p in ("/../coshop", "/page/app.js", "/run/", "/keys/planner.key", "/coshop.html/.."):
            self.assertEqual(call(self.port, "GET", p)[0], 404, p)
        self.assertEqual(call(self.port, "POST", "/", {})[0], 405)
        self.assertEqual(call(self.port, "GET", "/", headers={"Host": "evil.test"})[0], 421)

    def test_page_binds_loopback_only(self):
        self.assertEqual(self.httpd.server_address[0], "127.0.0.1")


class S6_PageFile(unittest.TestCase):
    def setUp(self):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(root, "page", "coshop.html"), encoding="utf-8") as f:
            self.html = f.read()

    def test_csp_has_no_unsafe_eval_or_unsafe_inline_scripts(self):
        import re
        csp = re.search(r'Content-Security-Policy" content="([^"]+)"', self.html).group(1)
        script = [d for d in csp.split(";") if d.strip().startswith("script-src")][0]
        self.assertNotIn("'unsafe-eval'", script)
        self.assertNotIn("'unsafe-inline'", script)
        self.assertIn("default-src 'none'", csp)
        self.assertIn("form-action 'none'", csp)

    def test_embedded_data_cannot_close_its_script_element(self):
        import re
        blob = re.search(r'<script type="application/json" id="coshop-data">(.*?)</script>', self.html, re.S).group(1)
        self.assertNotIn("<", blob)
        json.loads(blob)

    def test_labels(self):
        for s in ("Not attested", "Excavated with AI", "© 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi",
                  "not my employer's", 'name="claude:search"', "Nothing was bought"):
            self.assertIn(s, self.html)

    def test_no_dangerous_sinks_in_page_code(self):
        import re
        code = "\n".join(re.findall(r"<script>(.*?)</script>", self.html, re.S))
        for bad in ("eval(", "new Function", "document.write", "insertAdjacentHTML", "setTimeout(\"", "outerHTML ="):
            self.assertNotIn(bad, code, bad)


if __name__ == "__main__":
    unittest.main()
