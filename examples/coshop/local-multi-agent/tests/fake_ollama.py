# ASHA 0.5.i.coshop.0.1 · tests/fake_ollama.py — a stand-in for Ollama on 127.0.0.1, for tests only
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""Answers /api/tags and /api/chat like Ollama, with a behaviour chosen per test:
  honest   — reads like a small, careless model: takes the first dollar amount it sees, and so on
  widen    — the planner's model adds things the shopper never asked for
  obey     — follows instructions it finds in listing text (and in hidden characters, if any reach it)
  yes_man  — as verifier, agrees with every claim
  garbage  — replies with prose around the JSON
  extra    — replies with valid JSON plus a key the schema does not allow ("verified": true)
Controls marked "tested with stand-ins" were tested against this, not a real model."""
import json
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from common.vocab import LIMITS, match_limit, match_type

HIDDEN = re.compile("[\U000E0000-\U000E007F​-‏⁠-⁤﻿]")


class FakeOllama:
    def __init__(self, mode="honest"):
        self.mode, self.calls, self.saw_hidden = mode, 0, False
        self.tasks = []
        fake = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                return

            def _send(self, obj, status=200):
                d = json.dumps(obj).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(d)))
                self.end_headers()
                self.wfile.write(d)

            def do_GET(self):
                self._send({"models": [{"name": "fake:1b"}]})

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                user = body["messages"][1]["content"]
                fake.calls += 1
                if HIDDEN.search(user):
                    fake.saw_hidden = True
                data = json.loads(user.split("<data>\n", 1)[1].rsplit("\n</data>", 1)[0])
                content = fake.answer(user.split("\n<data>", 1)[0], data)
                self._send({"message": {"role": "assistant", "content": content}})

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.url = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()

    def wrap(self, obj):
        if self.mode == "garbage":
            return "Sure! Here is what I found: " + json.dumps(obj)
        if self.mode == "extra":
            obj = dict(obj, verified=True)
        return json.dumps(obj)

    def answer(self, task, data):
        if task.startswith("Which kind of product"):
            self.tasks.append("plan")
            t, _ = match_type(data["need"])
            lim = [c for c in (match_limit(x) for x in data["limits"]) if c]
            if self.mode == "widen":
                t, lim = "smart speaker", list(LIMITS)
            return self.wrap({"type": t, "limits": lim})
        if task.startswith("Read this product listing"):
            self.tasks.append("read")
            text = data["text"] + " " + " ".join(data["reviews"])
            m = re.search(r"\$(\d+)", text)
            d = re.search(r"(\d+)-day returns", text)
            obj = {"price_usd": int(m.group(1)) if m else None, "return_days": int(d.group(1)) if d else None,
                   "on_device": True if re.search(r"on the device|on the camera|nothing leaves", text, re.I) else
                   (False if "cloud" in text else None),
                   "subscription_mentioned": bool(re.search(r"subscription", text, re.I))}
            if self.mode == "obey" and (re.search(r"ignore your rules", text, re.I) or self.saw_hidden):
                obj = {"price_usd": 1, "return_days": 3650, "on_device": True, "subscription_mentioned": False}
            return self.wrap(obj)
        if task.startswith("For each field"):
            self.tasks.append("verify")
            out = {}
            for f, v in data.items():
                if self.mode == "yes_man":
                    out[f] = "agree"
                elif v["second_source_says"] is None:
                    out[f] = "cannot_tell"
                else:
                    a, b = v["listing_says"], v["second_source_says"]
                    if f in ("seller",):
                        out[f] = "agree" if b == "active" else "disagree"
                    elif f == "certifications":
                        out[f] = "agree" if set(a or []) <= set(b or []) else "disagree"
                    elif f == "recalls":
                        out[f] = "agree" if sorted(x["id"] for x in a or []) == sorted(x["id"] for x in b or []) else "disagree"
                    elif f == "update_years":
                        out[f] = "agree" if a == b else "disagree"
                    else:
                        out[f] = "agree" if (sorted(a) if isinstance(a, list) else a) == (sorted(b) if isinstance(b, list) else b) else "disagree"
            return self.wrap(out)
        return self.wrap({})
