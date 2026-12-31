# ASHA 0.5.i.coshop.0.1 · Build outline
# [2026-12-12 00:55 EST] · every item is planned until its stage is built and tested with a named command
# © 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI · Personal views from a private learning lab, not my employer's.

## Repo layout (asha4intent/asha-coshop, private)
```
coshop                 # CLI: up, down, kill, verify-log, test
common/                # signing.py (Ed25519, seq, run id) · web.py (127.0.0.1, Host, Origin, size caps, CSP) · client.py (guardian token, fail closed) · events.py (hash-only events, schema v1)
planner/  helper/  verifier/  guardian/  warden/  log/  feeds/
data/feeds/            # 4 stores, 2 upstreams, seller registry, maker docs; PLANTED.md
policy/guardian.json   # peers, routes, feeds allow-list, human-only list (pinned)
page/coshop.html       # one file: simulator alone, dashboard when services found
tests/                 # one test per invariant, named after it
asha/                  # the declarations
```

## Stages (each ends with tests run and statuses updated)
1. **Common core and feeds.** (done) This stage covers signing, Host and Origin checks, events, the feeds service with invented products, PLANTED.md and the refuse switch.
   - Tests: wrong key, replay, bad Host, no write route, and refusal ends as "could not check" (INV-11).
2. **Log, guardian and warden.** (done, with 5 × 10 MB rotation)
   - Log: public keys only, sequence and event_id checks, chain, `coshop verify-log`.
   - Guardian: pinned policy, decision tokens, fail closed, launch code with typed confirm, Rule of Two.
   - Warden: admission by pin, heartbeats, kill with timing and key revocation, stopped flag.
   - Tests: skip the guardian, guardian down, confirm without the launch code, kill all, edit a log line.
3. **Planner, helpers and verifier on code engines.** (done)
   - Planner: word check, least-loaded dispatch and avoid lists.
   - Verifier: second independent source rule, copy check, 5 attempts then "could not check", sole signer of "done", one ask per item.
   - Fault switch.
   - Tests: forged "done", shared-feed copies, fault switch at 50%, basket accounting.
4. **Product scoring chunks.** (done 2026-12-12: 62 checks, 10 parts, two helpers plus the verifier's own reading) Each ASHA part's first-pass checks are read as data from build 2026-12-04; any helper can score; the verifier re-checks.
5. **AI engines.** (done 2026-12-12 for the services: Ollama, tested with a stand-in; page engines labelled as falling back to code)
   - Ollama and the host AI app (Claude), with replies parsed by schema and an engine label carrying the fallback reason.
   - A code audit of the AI verifier.
   - Planted injections in plain text, base64 and Unicode.
   - Tested with stand-ins first; a real Ollama model is marked separately.
6. **The page.** (done 2026-12-12: page/coshop.html, one file, in-browser and dashboard; run journal) Now also: JavaScript versions of every agent (planner, helpers, verifier, scoring, and guardian, warden and log equivalents), with parity tests against the Python, so the whole co-shopper can run inside the browser.
   - Simulator mode and dashboard mode, with a mode label.
   - Labelled messages, the "Running now" line and the network badge.
   - The reader view, the kill switch, the fault switch and the stub buy ("Nothing was bought").
   - WebGPU compare and copy checks, and WebLLM.
   - localStorage with export and import.
7. **Security scan and delivery.** (scan done 2026-12-12; zip done; private repo waiting for Srini) A scan of the page (ESLint security rules plus a CSP check) and of the Python (Bandit), a grep showing no purchase code path, an egress test per engine, the zip, and the private repo.

8. **Real data on the laptop (0.2).** (done 2026-12-12 with stand-in replies; live on the Mac next) The fetcher is the only unit with outbound network; lookups only from plans the shopper previews and confirms; CPSC recalls and NIST NVD flaws for products the shopper names; Learn and Shop tabs.
9. **Next for real data.** Makers' own public pages as the second, independent source (check B); then retailer APIs with the shopper's own key (personal use only); the FCC Cyber Trust Mark registry once it is public.

## Not in 0.1 (Go capsules release)
Process sandbox, guard models, measured containment, passkey approvals, host EDR.
