# ASHA 0.5.i.coshop · tools/replay/film.py — film replay.html by stepping its clock (JPEG frames → one H.264 encode)
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
# Run: python3 tools/replay/film.py out.mp4            stills: python3 tools/replay/film.py --stills 6,14,24,40 prefix
import os, subprocess, sys
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
with sync_playwright() as p:
    exe = "/usr/bin/google-chrome"
    b = p.chromium.launch(executable_path=exe) if os.path.exists(exe) else p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 720})
    pg.goto("file://" + os.path.join(HERE, "replay.html")); pg.wait_for_timeout(500)
    dur = pg.evaluate("DUR")
    if sys.argv[1] == "--stills":
        for s in sys.argv[2].split(","):
            pg.evaluate(f"render({float(s)})"); pg.screenshot(path=f"{sys.argv[3]}_{float(s):05.1f}.png")
    else:
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", sys.argv[1]],
                              stdin=subprocess.PIPE)
        for i in range(int(dur * FPS) + 1):
            pg.evaluate(f"render({i / FPS})")
            ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
        ff.stdin.close(); ff.wait()
    b.close()
