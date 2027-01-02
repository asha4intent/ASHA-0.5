# Release notes — ASHA co-shopper, local multi-agent version

ASHA 0.5.i.coshop.0.2 · released alongside the single-file HTML version (`asha05-shopper.html`)

Code: Apache-2.0 · Text: © 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI · Personal views, not my employer's; shared to learn from yours. **Not attested.**

## What this is

The same co-shopper as the HTML page, run as separate agents on your own computer: a warden, a guardian, a planner, four helpers, a verifier, a fetcher, a feed server and a signed evidence log. Every message is signed with Ed25519. Every claim is checked a second way. Nothing is ever bought.

This version can also look up real products in two public U.S. records, CPSC recalls and NIST NVD security flaws, after you preview and confirm each lookup. The HTML page cannot, because browsers block those calls.

## Release checks (2026-12-16, Linux, Python 3.13)

| Check | Result |
| --- | --- |
| Unit tests (`unittest discover`) | 180 passed |
| Pins (`coshop pin --check`) | pins match |
| Page in a browser (`page_check.py --assert`, Chromium) | PAGE CHECK OK |
| End to end with offline stand-ins (`e2e_ci.py`) | all steps PASS, evidence verifies, keys deleted |
| Fresh folder, new venv, `pip install`, `coshop up`, `down`, `verify-log` | works |
| Dependencies (`pip-audit` on `requirements.txt`) | no known vulnerabilities |
| Licence split applied, page rebuilt, all checks above re-run | pass |
| Static scan (`bandit`, tests excluded) | 0 high, 0 medium, 8 low; none needs a change (below) |
| Secrets in tracked files | none found |

Bandit's 8 low findings, reviewed:
- 3 × `random` used for seeded, repeatable fault injection in practice runs, never for keys or codes.
- 2 × `subprocess`: the warden starts units with a fixed argument list, no shell, after a pin check.
- 2 × `try/except/pass`: evidence logging of a denial; a missing evidence log is still raised.
- 1 × "hardcoded password": a score table value (`"pass": 5`), a false positive.

## Known limits

- **Tested here on Linux only.** A Mac run reached "app is up". Windows, and Safari and Firefox against the local services, are untested. The GitHub Actions matrix (macOS, Windows, Linux; four browser engines) has not run yet.
- **Live CPSC and NVD were never called from the build machine.** Real checks were tested with offline stand-ins of their replies.
- **The optional in-browser AI (WebLLM) is untested** end to end.
- Results about named real products are public records as of a date. They are not ratings and not proof a product is safe. They stay on your computer.

## Not in this release

Pasting a product page, makers' pages as a second source, CISA KEV, and the planned Neurodiversity and Accessibility trunks. See the backlog.
