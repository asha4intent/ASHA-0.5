# ASHA 0.5.i.coshop.0.1 · browser check (headless Chrome via Playwright). © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
# Run: python3 tests/browser/page_check.py <repo> <screenshot.png>
# Drives page/coshop.html in headless Chrome: in-browser run, journal, evidence, console errors.
import http.server, threading, functools, sys, json, os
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
root = sys.argv[1]; shot = sys.argv[2]
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=os.path.join(root, "page"))
class Q(H.func):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=os.path.join(root, "page")))
threading.Thread(target=srv.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{srv.server_address[1]}/coshop.html"
out = {"console": [], "pageerrors": []}
with sync_playwright() as p:
    b = launch(p)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.on("console", lambda m: out["console"].append(f"{m.type}: {m.text}") if m.type in ("error", "warning") else None)
    pg.on("pageerror", lambda e: out["pageerrors"].append(str(e) + " @ " + (getattr(e, "stack", "") or "")[:300]))
    reqs = []
    pg.on("request", lambda r: reqs.append(r.url.split("?")[0]))
    pg.goto(url); pg.wait_for_timeout(1500)
    out["mode"] = pg.text_content("#mode"); out["gpu"] = pg.text_content("#gpu")
    tab = lambda t: (pg.click(f'.tabs a[href="#{t}"]'), pg.wait_for_timeout(150))
    out["default_tab_is_learn"] = pg.is_visible("#basket")
    tab("shop"); out["shop_real_off_explains"] = pg.is_visible("#roff") and not pg.is_visible("#ron") and "laptop" in (pg.text_content("#roff") or "")
    tab("setup")
    out["engine_options"] = pg.locator("#eng-verifier option").all_text_contents()
    out["settings_visible"] = pg.is_visible("#eng-verifier") and pg.is_visible("#fault")
    pg.select_option("#eng-helper-2", "webgpu"); pg.select_option("#eng-verifier", "webllm")
    tab("learn"); out["shop_criteria"] = [pg.text_content("#cshop"), pg.text_content("#csum")]
    out["criteria_above_basket"] = pg.locator("#criteria").bounding_box()["y"] < pg.locator("#basket").bounding_box()["y"]
    out["setsum"] = pg.text_content("#setsum")
    out["shop_has_no_settings"] = not pg.is_visible("#fault")
    out["shop_has_no_internals"] = not pg.is_visible("#board") and not pg.is_visible("#evsum") and not pg.is_visible("#net")
    pg.click("#go")
    # webllm asks to confirm a download: cancel it, so the verifier falls back to JavaScript and says why
    pg.wait_for_timeout(800)
    if pg.is_visible("#dlg"): pg.click("#dlgno")
    import time; t0=time.time()
    while not (pg.text_content("#status") or "").startswith(("Done","Stopped","Basket","This browser")) and time.time()-t0<120: pg.wait_for_timeout(500)
    out["status"] = pg.text_content("#status")
    out["egress_run1_js_webgpu_webllm_declined"] = sorted({u for u in reqs if not u.startswith(url.rsplit("/", 1)[0]) and not u.startswith("data:")})
    out["asks"] = pg.locator(".ask").count()
    out["results_tab_after_run"] = pg.is_visible("#asks") and pg.is_visible("#cbtn")
    # What counts
    first = pg.locator("details.asha summary").first
    out["tree_all"] = first.text_content()
    pg.click("#cbtn"); out["cbtn_opens_shop_panel"] = pg.is_visible("#cpanel") and pg.is_visible("#basket")
    pg.click('[data-preset="trunks"]'); pg.wait_for_timeout(200)
    out["btn_trunks_only"] = pg.text_content("#cbtn"); out["tree_trunks_only"] = pg.locator("details.asha summary").first.text_content()
    pg.click('[data-preset="all"]'); pg.click('[data-cid="earth"]'); pg.wait_for_timeout(200)
    out["btn_no_earth"] = pg.text_content("#cbtn"); out["tree_no_earth"] = pg.locator("details.asha summary").first.text_content()
    out["chip_earth"] = pg.locator('[data-cid="earth"]').text_content()
    pg.click('[data-preset="trunks"]'); pg.click('[data-cid="earth"]'); pg.click('[data-cid="CA-Q01"]'); pg.wait_for_timeout(200)
    out["btn_custom"] = pg.text_content("#cbtn"); out["tree_custom"] = pg.locator("details.asha summary").first.text_content()
    pg.locator("details.asha").first.evaluate("d => d.open = true") if False else None
    pg.click('[data-preset="all"]'); pg.wait_for_timeout(200)
    out["tree_back_to_all"] = pg.locator("details.asha summary").first.text_content()
    out["counts_restore_ok"] = out["tree_back_to_all"] == out["tree_all"]
    pg.click("#cdone")
    tab("how"); out["how_shows_board"] = pg.is_visible("#board") and pg.is_visible("#evsum")
    out["ran"] = {a: pg.text_content(f"#ran-{a}") for a in ["planner", "helper-1", "helper-2", "verifier"]}
    out["net"] = pg.text_content("#net"); out["evsum"] = pg.text_content("#evsum")
    out["journal"] = pg.locator("#jlist li").count()
    out["now"] = pg.text_content("#now"); out["wire"] = pg.locator("#wire li").count()
    pg.screenshot(path=shot, full_page=False)
    # stub buy on the first ask with a shortlist
    tab("results")
    if pg.locator("[data-buy]").count():
        pg.locator("[data-buy]").first.click(); pg.fill("#dlgin", "I confirm stub buy"); pg.click("#dlgok"); pg.wait_for_timeout(300)
        out["buy"] = pg.locator(".acts .fine").first.text_content()
    # egress, Ollama: only 127.0.0.1:11434 may be called (it is not running here, so the helper falls back and says why)
    reqs.clear()
    tab("setup"); pg.select_option("#eng-helper-3", "ollama"); pg.select_option("#eng-verifier", "javascript"); tab("learn"); pg.click("#go")
    t0 = time.time()
    while not (pg.text_content("#status") or "").startswith(("Done", "Stopped")) and time.time() - t0 < 120: pg.wait_for_timeout(500)
    pg.wait_for_timeout(300)
    out["egress_run2_ollama"] = sorted({u.split("/api")[0] for u in reqs if not u.startswith(url.rsplit("/", 1)[0]) and not u.startswith("data:")})
    tab("learn"); out["ran_helper3"] = pg.text_content("#ran-helper-3"); out["net_ollama"] = pg.text_content("#net")
    # hostile import: markup in every field that reaches the reader view
    X = '"><img id=pwned src=x onerror="window.PWN=1">'
    evil = {"v": 1, "kind": "asha-coshop-journal", "runs": [{"v": 1, "id": "evil1", "saved_at": X, "mode": X,
      "input": {"items": [{"need": X}], "engines": {"planner": X}, "fault_rate": X},
      "output": {"asks": [{"need": X, "outcome": X, "budget_usd": X, "limits": [X], "not_used": X, "why": X,
        "copies": [{"note": X}], "stores_not_read": [{"source": X, "reason": X}], "ai_disagreements": [{"product": X}],
        "shortlist": [{"title": X, "store": X, "price": X, "text_notes": [{"field": X, "ai_read": X}],
          "facts": [{"label": X, "value": X, "verdict": X, "truth": X, "from": [X], "upstreams": X}],
          "asha": {"tree": X, "tree_note": X, "weakest": X, "findings": {"length": X}, "note": X, "attested": X, "field_values": X,
                   "parts": {"business_logic": {"score": X, "coverage": X, "status": X}}}}],
        "also_qualifies": [{"title": X}], "excluded": [{"title": X, "reasons": X, "unknown": [X]}]}]},
      "evidence": {"events": X, "chain_ok": X, "sigs": [], "log_head": X}, "keys": {"verifier": X}},
      {"v": 1, "id": "evil2", "saved_at": X, "mode": "real (laptop)", "input": {"items": [{"need": X}], "engines": {}, "sources": [X], "fault_rate": 0},
       "output": {"asks": [{"kind": "real", "maker": X, "model": X, "outcome": X, "attested": X, "notes": [X],
         "facts": [{"label": X, "value": X, "verdict": X, "truth": X, "note": X, "from": [X]}],
         "sources": [{"source": X, "name": X, "status": X, "reason": X, "retrieved_at": X, "url": "javascript:alert(1)", "not_about_this_product": X}],
         "recalls": [{"id": X, "date": X, "title": X, "url": "javascript:alert(1)", "match": "match", "hazards": [X], "verdict": X, "note": X}],
         "flaws": [{"id": X, "severity": X, "score": X, "published": X, "summary": X, "url": X, "match": "possible", "verdict": X}],
         "left_out": [{"id": X, "why": X}]}]}, "evidence": {}, "keys": {}},
      {"v": 1, "id": "bad id!", "input": {}, "output": {}}]}
    tab("journal"); pg.fill("#jtext", json.dumps(evil)); pg.click("#jpaste"); pg.wait_for_timeout(500)
    out["import_msg"] = pg.text_content("#jmsg")
    pg.locator("[data-open]").first.click(); pg.wait_for_timeout(800)
    out["pwned_elements"] = pg.locator("#pwned").count()
    out["pwn_flag"] = pg.evaluate("() => window.PWN === 1") if False else None
    out["reader_after_import"] = (pg.text_content("#asks") or "")[:160]
    out["journal_rows"] = pg.locator("#jlist li").count()
    tab("journal"); pg.locator("[data-open]").nth(1).click(); pg.wait_for_timeout(800)
    out["pwned_elements_real_view"] = pg.locator("#pwned").count()
    out["js_links_real_view"] = pg.locator('#asks a[href^="javascript"]').count()
    out["real_view_rendered"] = "Not attested" in (pg.text_content("#asks") or "") or X[:10] in (pg.text_content("#asks") or "")
    tab("learn"); pg.screenshot(path=shot.replace(".png", "-shop.png"), full_page=True)
    tab("how"); pg.screenshot(path=shot.replace(".png", "-how.png"))
    pg.set_viewport_size({"width": 400, "height": 860}); tab("learn"); pg.screenshot(path=shot.replace(".png", "-phone.png"), full_page=True)
    tab("results"); pg.click("#cbtn"); pg.click('[data-cid="lean_agile"]'); pg.screenshot(path=shot.replace(".png", "-results.png"))
    b.close()
print(json.dumps(out, indent=1))

# --assert: fail (exit 1) unless every check that matters in any browser passed — used by CI on each browser engine
if "--assert" in sys.argv:
    must = {"pageerrors": [], "default_tab_is_learn": True, "shop_real_off_explains": True, "settings_visible": True,
            "shop_has_no_settings": True, "results_tab_after_run": True, "counts_restore_ok": True,
            "pwned_elements": 0, "pwned_elements_real_view": 0, "js_links_real_view": 0,
            "egress_run1_js_webgpu_webllm_declined": [], "buy": "Nothing was bought — this is a test."}
    bad = {k: out.get(k) for k, v in must.items() if out.get(k) != v}
    if not str(out.get("status", "")).startswith("Done"):
        bad["status"] = out.get("status")
    if bad:
        print("FAILED:", json.dumps(bad))
        sys.exit(1)
    print("PAGE CHECK OK")
