# ASHA 0.5.i.coshop.0.1 · dashboard check against live services. © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
# Run: python3 coshop up --page  (then)  python3 tests/browser/dash_check.py <launch code>
import sys, json, time
from playwright.sync_api import sync_playwright


def launch(p):
    """COSHOP_BROWSER = chromium (default), firefox or webkit (Safari's engine). Uses the installed Chrome when no
    Playwright Chromium is present (the build workspace)."""
    import os
    name = os.environ.get("COSHOP_BROWSER", "chromium")
    if name == "chromium" and os.path.exists("/usr/bin/google-chrome") and not os.environ.get("CI"):
        return p.chromium.launch(executable_path="/usr/bin/google-chrome")
    if name == "msedge":
        return p.chromium.launch(channel="msedge")
    return getattr(p, name).launch()
code = sys.argv[1]; out = {"console": [], "pageerrors": []}
with sync_playwright() as p:
    b = launch(p)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.on("console", lambda m: out["console"].append(f"{m.type}: {m.text}") if m.type == "error" else None)
    pg.on("pageerror", lambda e: out["pageerrors"].append(str(e)))
    pg.goto("http://127.0.0.1:8800/"); pg.wait_for_timeout(1500)
    out["mode"] = pg.text_content("#mode")
    pg.fill("#lcode", code); pg.click("#go")
    t0 = time.time()
    while not (pg.text_content("#status") or "").startswith(("Done", "Stopped", "Basket", "Launch", "Still")) and time.time() - t0 < 200:
        pg.wait_for_timeout(1000)
    out["status"] = pg.text_content("#status"); out["asks"] = pg.locator(".ask").count()
    out["ran"] = {a: pg.text_content(f"#ran-{a}") for a in ["planner", "helper-1", "verifier"]}
    out["evsum"] = pg.text_content("#evsum"); out["wire"] = pg.locator("#wire li").count(); out["journal"] = pg.locator("#jlist li").count()
    if pg.locator("[data-buy]").count():
        pg.locator("[data-buy]").first.click(); pg.wait_for_timeout(800)
        out["phrase"] = pg.text_content("#dlg code"); pg.fill("#dlgin", out["phrase"]); pg.click("#dlgok"); pg.wait_for_timeout(1000)
        out["buy"] = pg.locator(".acts .fine").first.text_content()
    pg.locator("[data-ans=accept]").first.click(); pg.wait_for_timeout(500)
    out["accept"] = pg.locator(".acts .fine").nth(1).text_content() if pg.locator(".acts .fine").count() > 1 else None
    pg.screenshot(path="/home/claude/shots/dash.png")
    pg.evaluate("1") if False else None
    pg.click('.tabs a[href="#learn"]'); pg.wait_for_timeout(200)
    out["kill_label"] = pg.text_content("#kill").strip(); out["kill_enabled_idle"] = pg.locator("#kill").is_enabled()   # a standing control: active with nothing running
    pg.click("#kill"); pg.wait_for_timeout(4000)
    out["kill"] = pg.text_content("#status"); out["kill_after"] = pg.locator("#kill").is_enabled()
    b.close()
print(json.dumps(out, indent=1))
