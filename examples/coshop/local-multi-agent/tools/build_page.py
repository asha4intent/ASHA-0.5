# ASHA 0.5.i.coshop.0.1 · tools/build_page.py — build page/coshop.html: one self-contained file
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""Inlines the data (as JSON in a non-executing script element, with every < written as \\u003c), core.js,
runtime.js and app.js into page/template.html, and writes a Content-Security-Policy whose script-src lists the
SHA-256 of each inline script, so no other inline script can run. Usage: python3 tools/build_page.py"""
import base64
import hashlib
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return f.read()


def h(s):
    return "'sha256-" + base64.b64encode(hashlib.sha256(s.encode("utf-8")).digest()).decode() + "'"


def build(artifact=False):
    data = {"feeds": json.loads(read("data/feeds/feeds.json")),
            "checks": [json.loads(l) for l in read("data/asha/checks_build_2026-12-04.jsonl").splitlines() if l.strip()],
            "rules": json.loads(read("data/asha/product_rules.json")),
            "policy": json.loads(read("policy/guardian.json")),
            "sources": {sid: {k: src[k] for k in ("name", "what_it_answers", "host", "search_params", "rate", "needs_key", "terms", "doc")}
                        for sid, src in json.loads(read("data/sources/registry.json"))["sources"].items()}}
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    core, runtime, app = read("page/core.js"), read("page/runtime.js"), read("page/app.js")
    for name, src in (("core.js", core), ("runtime.js", runtime), ("app.js", app)):
        if "</script" in src.lower():
            raise SystemExit(f"{name} contains </script")
    csp = "; ".join([
        "default-src 'none'",
        f"script-src {h(core)} {h(runtime)} {h(app)} https://cdn.jsdelivr.net 'wasm-unsafe-eval'",
        "style-src 'unsafe-inline'",
        "font-src data:",
        "img-src data: blob:",
        "connect-src 'self' http://127.0.0.1:* https://cdn.jsdelivr.net https://huggingface.co https://*.huggingface.co https://*.hf.co https://raw.githubusercontent.com",
        "worker-src 'self' blob:",
        "base-uri 'none'", "form-action 'none'", "object-src 'none'"])
    faces = []
    for fam, f, w in (("Inter", "inter-latin-400-normal", 400), ("Inter", "inter-latin-600-normal", 600),
                      ("Space Grotesk", "space-grotesk-latin-500-normal", 500), ("Space Grotesk", "space-grotesk-latin-700-normal", 700)):
        with open(os.path.join(ROOT, "page", "fonts", f + ".woff2"), "rb") as fh:
            b64 = base64.b64encode(fh.read()).decode()
        faces.append(f"@font-face{{font-family:'{fam}';font-style:normal;font-weight:{w};font-display:swap;"
                     f"src:url(data:font/woff2;base64,{b64}) format('woff2')}}")
    import datetime
    stamp = hashlib.sha256((core + runtime + app).encode()).hexdigest()[:8]
    est = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-5))).strftime("%Y-%m-%d %H:%M EST")
    page = read("page/template.html").replace("{{BUILD}}", f"Build {stamp} · {est}")
    for k, v in (("{{CSP}}", csp), ("{{FONTS}}", "\n".join(faces)), ("{{DATA}}", blob), ("{{CORE}}", core), ("{{RUNTIME}}", runtime), ("{{APP}}", app)):
        page = page.replace(k, v)
    if artifact:
        # Inside Claude the frame enforces its own CSP (no fetch to other hosts); the page's own meta CSP is left out
        # so it cannot block the host's runtime (claude.use). Local copies keep the strict hash-only CSP.
        page = page.replace(f'<meta http-equiv="Content-Security-Policy" content="{csp}">\n', "")
    out = os.path.join(ROOT, "page", "coshop-artifact.html" if artifact else "coshop.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(page)
    return out, len(page.encode())


if __name__ == "__main__":
    import sys
    for art in (False, True) if "--all" in sys.argv else (("--artifact" in sys.argv),):
        out, n = build(artifact=art)
        print(out, n, "bytes")
