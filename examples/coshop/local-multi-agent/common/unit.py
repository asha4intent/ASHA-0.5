# ASHA 0.5.i.coshop.0.1 · common/unit.py — start one unit from its run folder
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""Usage (by the warden only): python3 -m common.unit <unit> <run_dir>

The unit reads run_dir/topology.json and run_dir/public_keys.json, and only its own key file
run_dir/keys/<unit>.key. It writes unit_start to the log before serving; if the log will not take
it, the unit exits (no evidence, no action). It sends a signed heartbeat to the warden every 5 s."""
import json
import os
import sys
import threading
import time

from . import VERSION
from .client import signed_post
from .emit import Emitter, NoEvidence
from .signing import AgentKey, KeyRing

HEARTBEAT_S = 5


def load(run_dir):
    with open(os.path.join(run_dir, "topology.json"), encoding="utf-8") as f:
        topo = json.load(f)
    with open(os.path.join(run_dir, "public_keys.json"), encoding="utf-8") as f:
        pubs = json.load(f)["public_keys"]
    return topo, pubs


def url(topo, unit):
    return f"http://127.0.0.1:{topo['units'][unit]['port']}"


def build(unit, run_dir):
    topo, pubs = load(run_dir)
    run_id = topo["run_id"]
    key = AgentKey.from_file(unit, os.path.join(run_dir, "keys", f"{unit}.key"))
    ring = KeyRing(run_id, unit, pubs)
    port = topo["units"][unit]["port"]
    emitter = None if unit == "log" else Emitter(key, run_id, VERSION, url(topo, "log"))

    def on_deny(code, route, sender):
        if emitter is None:
            return
        try:
            f = {"decision": "deny", "reason_code": code[:48]}
            if sender and sender in pubs:
                f["peer"] = sender
            emitter.emit("denied", **f)
        except Exception:
            pass

    if unit == "log":
        from log.serve import Log
        rot = topo.get("log_rotate", {})
        from common.client import signed_post
        urls = {u: url(topo, u) for u in topo["units"]}

        def session_check(sess):
            st, r = signed_post(key, topo["run_id"], "guardian", urls["guardian"] + "/human/check_session",
                                {"session": sess}, timeout=5)
            return st == 200 and r.get("ok") is True
        svc = Log(os.path.join(run_dir, "coshop.jsonl"), ring, key=key,
                  max_bytes=int(rot.get("max_bytes", 10 * 1024 * 1024)), keep=int(rot.get("files", 5)),
                  session_check=session_check).service(port, page_origin=topo.get("page_origin"))
    elif unit == "guardian":
        from guardian.serve import Guardian, load_policy
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(run_dir, "launch.json"), encoding="utf-8") as f:
            launch = json.load(f)
        g = Guardian(key, ring, load_policy(os.path.join(here, "policy", "guardian.json")), launch, emitter)
        svc = g.service(port, page_origin=topo.get("page_origin"), on_deny=on_deny)
    elif unit == "planner":
        from planner.serve import Planner
        urls = {u: url(topo, u) for u in topo["units"]}
        helpers = sorted(u for u in topo["units"] if u.startswith("helper-"))
        svc = Planner(key, ring, urls, helpers, emitter, topo.get("page_origin"),
                      ai_url=topo.get("ollama_url", "http://127.0.0.1:11434")).service(port, on_deny=on_deny)
    elif unit == "verifier":
        from verifier.serve import Verifier
        urls = {u: url(topo, u) for u in topo["units"]}
        svc = Verifier(key, ring, urls, emitter, topo.get("page_origin"),
                       ai_url=topo.get("ollama_url", "http://127.0.0.1:11434")).service(port, on_deny=on_deny)
    elif unit.startswith("helper-"):
        from helper.serve import Helper
        urls = {u: url(topo, u) for u in topo["units"]}
        svc = Helper(unit, key, ring, urls, emitter,
                     ai_url=topo.get("ollama_url", "http://127.0.0.1:11434")).service(port, on_deny=on_deny)
    elif unit == "fetcher":
        from fetcher.serve import Fetcher, standin_transport
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(here, "policy", "guardian.json"), encoding="utf-8") as f:
            egress = json.load(f).get("egress", {}).get("fetcher", [])
        sd = topo.get("fetch_standin")
        svc = Fetcher(key, ring, run_id, url(topo, "guardian"), egress, emitter, real_data=topo.get("real_data", False),
                      transport=standin_transport(sd) if sd else None,
                      cache_dir=os.path.join(run_dir, "cache")).service(port, on_deny=on_deny)
    elif unit == "feeds":
        from feeds.serve import Feeds
        svc = Feeds(refuse=topo.get("feeds_refuse")).service(port, ring, on_deny=on_deny)
    else:
        raise SystemExit(f"unknown unit {unit}")
    return topo, key, emitter, svc


def heartbeat(topo, key, unit):
    w = url(topo, "warden") + "/heartbeat"
    while True:
        signed_post(key, topo["run_id"], "warden", w, {"unit": unit}, timeout=3)
        time.sleep(HEARTBEAT_S)


def main(argv):
    unit, run_dir = argv[1], argv[2]
    topo, key, emitter, svc = build(unit, run_dir)
    if emitter is not None:
        for _ in range(50):  # the log may still be starting
            try:
                emitter.emit("unit_start", decision="ok")
                break
            except NoEvidence:
                time.sleep(0.2)
        else:
            print(f"{unit}: the log did not accept unit_start; not starting", file=sys.stderr)
            return 3
    if "warden" in topo["units"]:
        threading.Thread(target=heartbeat, args=(topo, key, unit), daemon=True).start()
    svc.serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
