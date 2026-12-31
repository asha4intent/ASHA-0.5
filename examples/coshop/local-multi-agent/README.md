# ASHA co-shopper (ASHA 0.5.i.coshop.0.2) — local multi-agent release

A multi-agent co-shopper built as **ASHA in action**: a planner, four helpers and a verifier sign every message, check every claim a second way, and show what was checked, from where, and what could not be checked. Nothing is ever bought.

© 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI · Personal views from a private learning lab, not my employer's; shared as an invitation to learn from your ideas. **Not attested.**

## Watch first (2 min 20 s)

`video/coshop-user-guide.mp4` shows the install, where the launch code appears, the port each agent listens on (all plain HTTP on 127.0.0.1, not MCP), the criteria, the agents at work, the per-check view of the results, and the banyan test, with subtitles and the licence line burned in (`video/coshop-user-guide.srt` is the same text). It was recorded by running this code in a sandbox, not on a laptop: the products are invented, and the real-lookup part used stand-in replies because the sandbox cannot reach CPSC or NVD. The voice is synthetic.

## Two ways to use it

| | What it does | Where it runs |
|---|---|---|
| **How to use coshop** (practice) | Checks invented products, makers and stores; every claim against a second, independent source; ASHA first-pass scores with your own criteria | Any current browser: open `page/coshop.html`, or the page inside Claude |
| **Shop** (real checks) | Looks up products you name in public U.S. records — CPSC recalls and NIST NVD security flaws — after you preview and confirm every lookup | Your laptop: macOS or Windows, with the co-shopper's services running |

## Run it on your laptop

Python 3.11 or newer. A Mac's built-in `python3` is 3.9 and is too old: install Python 3.12 from python.org or Homebrew.

**First time: make a private Python folder (a virtual environment) inside the unzipped folder.** Homebrew's Python refuses `pip install` outside one ("externally-managed-environment").

| | macOS (Terminal) | Windows (PowerShell) |
|---|---|---|
| Make it, once | `python3.12 -m venv .venv` | `py -3.12 -m venv .venv` |
| Turn it on, each new window | `source .venv/bin/activate` | `.venv\Scripts\Activate.ps1` |
| Install, once | `python -m pip install -r requirements.txt` | `python -m pip install -r requirements.txt` |

With it turned on, you can type `python` in place of `python3` or `py` in the commands below. If PowerShell refuses to run `Activate.ps1`, run `Set-ExecutionPolicy -Scope Process RemoteSigned` in that window first.

| | macOS (Terminal) | Windows (PowerShell) |
|---|---|---|
| Practice only | `python3 coshop up --page` | `py coshop up --page` |
| Real checks | `python3 coshop up --page --real` | `py coshop up --page --real` |
| Real checks, offline stand-ins | `python3 coshop up --page --real --standin tests/fixtures/real` | `py coshop up --page --real --standin tests/fixtures/real` |
| Check a run's evidence | `python3 coshop verify-log run/<run folder>` | `py coshop verify-log run\<run folder>` |

Then open **http://127.0.0.1:8800** in any current browser and type the launch code it printed. **Ctrl+C** in the same window stops every agent and deletes the run's private keys (so does `coshop down <run folder>` from another window).

**Browsers:** current Chrome, Edge, Firefox and Safari. The page signs each agent's message with Ed25519 in the browser's own Web Crypto (Chrome and Edge 137+, Firefox 129+, Safari 17+). Engines for each agent, picked in Settings: built-in checks (JavaScript), the graphics chip for score sums (WebGPU, where the browser offers it), AI in your browser (WebLLM, downloads a model only after you confirm), Claude (inside Claude only, asks before sending text), AI on this computer (Ollama, 127.0.0.1 only). Whatever cannot run falls back to built-in checks and says why.

## What keeps real checks legitimate

- Real data is **off** unless you start with `--real`; only the **fetcher** can reach the internet, and only `www.saferproducts.gov` and `services.nvd.nist.gov`.
- Every lookup is shown to you first, exactly as it will be sent, and needs one typed confirmation ("I confirm these lookups"); helpers name lookups by id and cannot change them.
- robots.txt is read first; one request per lookup; a refusal, rate limit, timeout or odd reply ends as **could not check** — never a retry or another route.
- No store site is read, nothing signs in, no cookie is kept, nothing is bought. Personal use. Results about named real products stay on your computer; they are public records as of a date, not ratings and not proof a product is safe.

## Platform notes

- **Key files** are readable by you only: mode bits on macOS and Linux; on Windows the run folder's access list is replaced with your account alone (`icacls`), and the run refuses to start if that fails.
- **No keys.** Both sources are read without a key or sign-in; the fetcher waits to stay inside each source's public limit (CPSC 1 per 2 s, NVD 5 per 30 s).
- **HTTPS certificates** are always checked; the open-source `certifi` bundle is used when installed (python.org's macOS Python has no system certificates until its "Install Certificates" step).
- All text files are read and written as UTF-8 on every platform.

## Tests

```
python -m unittest discover -s tests -p "test_*.py"     # 180 tests; needs Node 22 for the JavaScript parity tests
python tests/browser/page_check.py . shot.png --assert   # the page in a browser (COSHOP_BROWSER=chromium|firefox|webkit|msedge)
python tests/browser/e2e_ci.py                           # start the services, run a real check (stand-ins), stop, verify
```
`.github/workflows/checks.yml` runs all three on macOS, Windows and Linux, and the page in Chromium, Firefox, WebKit (Safari's engine) and Edge.

## Where things are

`coshop` (launcher) · `common/` (signing, events, web, platform) · `planner/ helper/ verifier/ guardian/ warden/ log/ feeds/ fetcher/` (one unit each) · `asha/` (one ASHA 0.5 declaration per unit, declare mode, first pass, Not attested) · `page/` (the page, built by `tools/build_page.py`) · `data/` (invented feeds, ASHA checks, source registry) · `policy/guardian.json` (pinned) · `pins.json` (review its diff before committing) · `CONTROLS.md` (every control: planned / built / tested, with the command) · `REAL_DATA_0.2.md`.

## Licence

Code is Apache-2.0 (`LICENSE`). Text, ASHA declarations and invented test data are CC BY 4.0 (`LICENSE-docs.md`). See `NOTICE`. The same split as the ASHA-0.5 repository.
