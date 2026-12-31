# ASHA 0.5.i.coshop · tools/replay/record_run.py — make one clean run log (practice data) for the animation
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
# Run: python3 tools/replay/record_run.py   → writes tools/replay/run.jsonl (signed, hash-only; no product words)
import os, re, shutil, subprocess, sys, time
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
up = subprocess.Popen([sys.executable, "coshop", "up", "--page", "--real", "--standin", os.path.join("tests", "fixtures", "real")],
                      cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", env={**os.environ, "PYTHONUNBUFFERED": "1", "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"})
code = run_dir = None; lines = []; t0 = time.time()
while time.time() - t0 < 60 and not (code and run_dir and any("Dashboard:" in l for l in lines)):
    line = up.stdout.readline()
    if not line: break
    lines.append(line)
    m = re.search(r"\b([A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4})\b", line); code = code or (m.group(1) if m else None)
    m = re.search(r"(\S*run-\d{8}-\d{6}-[0-9a-f]{6})", line); run_dir = run_dir or (m.group(1) if m else None)
if not (code and run_dir): sys.exit("coshop up did not start")
run_dir = run_dir if os.path.isabs(run_dir) else os.path.join(ROOT, run_dir)
time.sleep(8)
try:
    with sync_playwright() as p:
        exe = "/usr/bin/google-chrome"
        b = p.chromium.launch(executable_path=exe) if os.path.exists(exe) else p.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 900})
        pg.goto("http://127.0.0.1:8800/"); pg.wait_for_timeout(1500)
        for i, (mk, md) in enumerate([("Brightwell", "Keystone 2"), ("Kestrel Home", "Lumen Cam"), ("Orchard", "Hub Mini")]):
            if i: pg.click("#radd")
            pg.fill(f"#rmk-{i}", mk); pg.fill(f"#rmd-{i}", md)
        pg.fill("#lcode2", code); pg.click("#rgo"); pg.wait_for_timeout(2500)   # the shopper reads the preview
        pg.fill("#dlgin", pg.text_content("#dlg code")); pg.click("#dlgok")
        t = time.time()
        while not (pg.text_content("#rstatus") or "").startswith("Done") and time.time() - t < 150: pg.wait_for_timeout(500)
        print(pg.text_content("#rstatus")); b.close()
finally:
    subprocess.run([sys.executable, "coshop", "down", run_dir], cwd=ROOT, timeout=60)
    try: up.wait(timeout=60)
    except subprocess.TimeoutExpired: up.kill()
v = subprocess.run([sys.executable, "coshop", "verify-log", run_dir], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
print(v.stdout.strip())
shutil.copy(os.path.join(run_dir, "coshop.jsonl"), os.path.join(ROOT, "tools", "replay", "run.jsonl"))
