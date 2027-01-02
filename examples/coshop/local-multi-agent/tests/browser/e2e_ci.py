# ASHA 0.5.i.coshop.0.2 · tests/browser/e2e_ci.py — start the real services, run a real check in a browser, stop them
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
# Run (any OS): python tests/browser/e2e_ci.py      Stand-in replies only: nothing leaves the computer.
"""Proves on each operating system that `coshop up --page --real --standin` starts, a real check runs end to end
in a browser (preview, typed confirm, results, journal), `coshop down` stops every unit, the run's private keys are
deleted and the evidence verifies."""
import json
import os
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.update(PYTHONUTF8="1", PYTHONIOENCODING="utf-8")   # Windows consoles default to cp1252; the units print an em dash
up = subprocess.Popen([sys.executable, "coshop", "up", "--page", "--real", "--standin", os.path.join("tests", "fixtures", "real")],
                      cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                      env={**os.environ, "PYTHONUNBUFFERED": "1", "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"})   # a piped python buffers print(); the launch code would never arrive
code, run_dir, lines = None, None, []
import queue
import threading
q = queue.Queue()
threading.Thread(target=lambda: [q.put(l) for l in up.stdout] or q.put(None), daemon=True).start()   # readline() alone cannot time out
t0 = time.time()
def watchdog():   # a hung run must say where it hung: a job stopped by its time limit keeps no log
    time.sleep(1200)
    print("e2e watchdog: still running after 20 minutes; coshop up output so far:\n" + "\n".join(lines[-60:]), flush=True)
    try:
        log = os.path.join(run_dir if run_dir and os.path.isabs(run_dir) else os.path.join(ROOT, run_dir or "run"), "coshop.jsonl")
        with open(log, encoding="utf-8") as f:
            for l in f.readlines()[-40:]:
                d = json.loads(l)
                print("  evidence:", d.get("event"), d.get("peer"), d.get("decision"), d.get("reason_code"), flush=True)
    except Exception as e:
        print("  (no evidence log readable:", repr(e), ")", flush=True)
    os._exit(3)
threading.Thread(target=watchdog, daemon=True).start()
while time.time() - t0 < 90 and not (code and run_dir and any("Dashboard:" in l for l in lines)):
    try:
        line = q.get(timeout=2)
    except queue.Empty:
        continue
    if line is None:
        break
    lines.append(line.rstrip())
    m = re.search(r"\b([A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4})\b", line)
    code = code or (m.group(1) if m else None)
    m = re.search(r"(\S*run-\d{8}-\d{6}-[0-9a-f]{6})", line)
    run_dir = run_dir or (m.group(1) if m else None)
if not (code and run_dir):
    print("coshop up did not start; output so far:\n" + "\n".join(lines), flush=True)
    up.kill()
    sys.exit("coshop up did not start")
if not os.path.isabs(run_dir):
    run_dir = os.path.join(ROOT, run_dir)
time.sleep(8)   # the warden starts and admits each unit
shot = os.path.join(ROOT, "e2e.png")
r = subprocess.run([sys.executable, os.path.join("tests", "browser", "real_check.py"), code, shot], cwd=ROOT,
                   capture_output=True, text=True, encoding="utf-8", timeout=240)
try:
    out = json.loads(r.stdout)
except ValueError:
    print(r.stdout[-3000:], r.stderr[-3000:]); out = {}
subprocess.run([sys.executable, "coshop", "down", run_dir], cwd=ROOT, timeout=60)
try:
    up.wait(timeout=60)
except subprocess.TimeoutExpired:
    up.kill()
v = subprocess.run([sys.executable, "coshop", "verify-log", run_dir], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=60)
checks = {
    "no page errors": out.get("pageerrors") == [],
    "landed on Shop": out.get("lands_on_shop") is True,
    "preview lists 6 lookups": len(out.get("preview_rows") or []) == 6,
    "three products checked": str(out.get("status", "")).startswith("Done: 3 products checked"),
    "Shop ranks checked first, could-not-check last": (lambda r: len(r) == 3 and r[0].startswith("1.") and "Partly" not in r[0] and "Partly" in r[2])(out.get("shop_rank") or []),
    "journal saved the run": "real (laptop)" in str(out.get("journal_first")),
    "cancel sends nothing": out.get("cancel_status") == "Cancelled. Nothing was sent.",
    "keys deleted": not os.path.exists(os.path.join(run_dir, "keys")),
    "launcher exited": up.poll() is not None,
    "evidence verifies": v.stdout.strip().splitlines()[-1].startswith("OK") if v.stdout.strip() else False,
}
for k, ok in checks.items():
    print(("PASS " if ok else "FAIL ") + k)
sys.exit(0 if all(checks.values()) else 1)
