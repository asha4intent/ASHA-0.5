# ASHA 0.5.i.coshop.0.1 · log/verify.py — `coshop verify-log`: rebuild trust from public keys alone
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""Checks every kept line of a run's evidence, across rotated files (oldest first): hash-only schema,
Ed25519 signature by the agent it names, the chain (prev_hash), per-agent sequence, unique event ids.
The first kept line must start from GENESIS, or from the hash in the newest anchor signed by the log
(written when the oldest file was rotated away). Needs only the run's public keys.
Usage: python3 -m log.verify <coshop.jsonl> <public_keys.json>"""
import json
import os
import sys

from common import events
from common.signing import KeyRing, canonical

KEEP_FILES = 5


def _paths(log_path, keep=KEEP_FILES):
    return [p for p in [f"{log_path}.{i}" for i in range(keep - 1, 0, -1)] + [log_path] if os.path.exists(p)]


def _anchor(log_path, ring):
    """Newest valid anchor signed by the log, or None. Unsigned or forged anchors are reported."""
    ap = os.path.splitext(log_path)[0] + ".anchors.jsonl"
    if not os.path.exists(ap):
        return None, 0, []
    good, dropped, problems = None, 0, []
    with open(ap, encoding="utf-8") as f:
        for i, raw in enumerate(f, 1):
            a = json.loads(raw)
            sig = a.pop("sig", None)
            if not sig or not ring.verify_detached("log", canonical(a), sig):
                problems.append((f"anchor {i}", "anchor_not_signed_by_log"))
                continue
            good, dropped = a, dropped + int(a.get("dropped_lines", 0))
    return good, dropped, problems


def verify(log_path, pubkeys: dict, run_id=None):
    problems, last_seq, seen, n = [], {}, set(), 0
    ring = KeyRing(run_id or "", "verifier-tool", pubkeys)
    anchor, dropped, aprob = _anchor(log_path, ring)
    problems += aprob
    start = anchor["dropped_last_hash"] if anchor else events.GENESIS
    last_hash, first = start, True
    files = _paths(log_path)
    for p in files:
        with open(p, encoding="utf-8") as f:
            for raw in f:
                n += 1
                where = f"{os.path.basename(p)}:{n}"
                try:
                    line = json.loads(raw)
                except ValueError:
                    problems.append((where, "not_json"))
                    continue
                if run_id is None and first:
                    ring.run_id = line.get("run_id", "")
                if line.get("prev_hash") != last_hash:
                    problems.append((where, "chain_broken" if not first else "chain_start_not_anchored"))
                first = False
                last_hash = events.line_hash(line)
                ev = {k: v for k, v in line.items() if k != "prev_hash"}
                try:
                    events.validate(ev, signed=True)
                except events.ContentRefused as e:
                    problems.append((where, f"schema:{e}"))
                    continue
                if not ring.verify_detached(ev["agent"], events.signing_bytes(ev), ev["sig"]):
                    problems.append((where, "bad_signature"))
                a, s = ev["agent"], ev["seq"]
                if a in last_seq and not (s == last_seq[a] + 1 or (ev["event_type"] == "unit_start" and s > last_seq[a])):
                    problems.append((where, "bad_sequence"))
                last_seq[a] = s
                if ev["event_id"] in seen:
                    problems.append((where, "duplicate_event"))
                seen.add(ev["event_id"])
    return {"lines": n, "files": len(files), "dropped_lines": dropped, "ok": not problems,
            "problems": problems, "last_hash": last_hash}


def main(argv):
    with open(argv[2], encoding="utf-8") as f:
        keys = json.load(f)
    r = verify(argv[1], keys.get("public_keys", keys), keys.get("run_id"))
    note = f" · {r['dropped_lines']} older lines rotated away (anchored)" if r["dropped_lines"] else ""
    print(("OK" if r["ok"] else "BROKEN") + f" · {r['lines']} lines in {r['files']} file(s){note}")
    for i, p in r["problems"][:50]:
        print(f"  {i}: {p}")
    return 0 if r["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
