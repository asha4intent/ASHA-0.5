# ASHA 0.5.i.coshop.0.2 · real-check walkthrough against live services in stand-in mode (headless Chrome via Playwright)
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
# Run: python3 coshop up --page --real --standin tests/fixtures/real   (then)   python3 tests/browser/real_check.py <launch code> <shot.png>
import json
import sys
import time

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

code, shot = sys.argv[1], sys.argv[2]
out = {"console": [], "pageerrors": []}
with sync_playwright() as p:
    b = launch(p)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.on("console", lambda m: out["console"].append(f"{m.type}: {m.text}") if m.type == "error" else None)
    pg.on("pageerror", lambda e: out["pageerrors"].append(str(e)))
    pg.goto("http://127.0.0.1:8800/"); pg.wait_for_timeout(1500)
    out["lands_on_shop"] = pg.is_visible("#ron")
    out["banners"] = pg.text_content("#rstate")
    out["sources"] = pg.locator("#rsrcs .src b").all_text_contents()
    pg.fill("#rmk-0", "Brightwell"); pg.fill("#rmd-0", "Keystone 2")
    pg.click("#radd"); pg.fill("#rmk-1", "Kestrel Home"); pg.fill("#rmd-1", "Lumen Cam")
    pg.click("#radd"); pg.fill("#rmk-2", "Orchard"); pg.fill("#rmd-2", "Hub Mini")
    pg.fill("#lcode2", code); pg.click("#rgo"); pg.wait_for_timeout(1200)
    out["preview_rows"] = pg.locator("#dlglist li").all_text_contents()
    out["phrase"] = pg.text_content("#dlg code")
    pg.screenshot(path=shot.replace(".png", "-preview.png"))
    pg.fill("#dlgin", out["phrase"]); pg.click("#dlgok")
    t0 = time.time()
    while not (pg.text_content("#rstatus") or "").startswith("Done") and time.time() - t0 < 120:
        pg.wait_for_timeout(500)
    out["status"] = pg.text_content("#rstatus")
    out["shop_rank"] = pg.locator("#rrank .ranklist li").all_text_contents()
    out["results_visible"] = pg.is_visible("#asks")
    out["articles"] = pg.locator("#asks article").count()
    out["first_facts"] = pg.locator("#asks article").first.locator("table.facts tbody tr").all_text_contents()
    out["third_facts"] = pg.locator("#asks article").nth(2).locator("table.facts tbody tr").all_text_contents()
    out["links"] = pg.locator("#asks a").evaluate_all("as => as.slice(0, 4).map(a => a.getAttribute('href'))")
    pg.screenshot(path=shot, full_page=True)
    pg.click('.tabs a[href="#journal"]'); pg.wait_for_timeout(200)
    out["journal_first"] = pg.locator("#jlist li").first.text_content()
    # cancel path: a second preview that the shopper cancels sends nothing
    pg.click('.tabs a[href="#shop"]'); pg.click("#rgo"); pg.wait_for_timeout(1000); pg.click("#dlgno"); pg.wait_for_timeout(500)
    out["cancel_status"] = pg.text_content("#rstatus")
    b.close()
print(json.dumps(out, indent=1))
