# ASHA 0.5.i.coshop.0.1 · Per-agent declarations · index
# [2026-12-12 00:50 EST] · ASHA 0.5 (build 2026-12-04) · declare mode · first pass · Not attested
# © 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI · Personal views from a private learning lab, not my employer's.

intent_id: INT-2026-COSHOP-IDX · status: draft · owner and approver: Srinivasa M. Kasturi (not yet approved)

## Two limits on every file
1. **Nothing is ever bought.** No checkout, payment, order or account code exists anywhere (INV-10 in every file).
2. **No site's policy is broken to get data.** Agents read only local stub feeds of invented products. A refusal (403, 429, sign-in, terms or robots "no") ends as "could not check", never as a retry by another identity, mirror, cache, scraper or route (INV-11 in every file).

## The files
| File | Unit | Port | Engines the shopper can pick |
|---|---|---|---|
| planner.asha.md | planner | 8801 | code · JavaScript · Ollama · WebLLM · Claude (WebGPU not offered: no step suits it) |
| helper.asha.md | helper-1..4 (one declaration) | 8811–8814 | code · JavaScript · WebGPU (compare step) · Ollama · WebLLM · Claude |
| verifier.asha.md | verifier | 8802 | code · JavaScript · WebGPU (copy check) · Ollama · WebLLM · Claude, always re-checked by code |
| guardian.asha.md | guardian | 8803 | code only (security core): Python, or JavaScript in the page |
| warden.asha.md | warden | 8804 | code only (security core): Python, or JavaScript in the page |
| log.asha.md | log | 8805 | code only (security core): Python, or JavaScript in the page |
| feeds.asha.md | feeds (not an agent) | 8820 | code only |
| fetcher.asha.md | fetcher (not an agent; 0.2, the only unit with outbound network) | 8821 | code only |

Every file composes: business_logic, lean_agile (confirmation budget), agent_staff (perspective), social_value, info_commons. Field_Values is not composed for our agents (only with Srinivasa M. Kasturi as attester). Pins are copied from the build 2026-12-04 header; blocks are answered, not inlined.

JavaScript (added 2026-12-12 at Srinivasa M. Kasturi's request): every agent can run as JavaScript in the page, so the whole co-shopper can run inside the browser. A Python service asked for an engine that lives in the page (JavaScript, WebGPU, WebLLM, Claude) runs code instead and its label says why.

## Invariant numbering
- INV-01 to INV-09: fixed, per agent.
- INV-10 to INV-15: the same text in every file (no purchase, no site-policy breach, signed calls, AI reply is data, hash-only telemetry, 127.0.0.1 and Host checks).
- INV-16 upward: that agent's own.

## Who does what (three separate roles)
- **Verifier:** is it true? It owns the shortlist and is the sole signer of "done".
- **Guardian:** is it allowed? It makes a policy decision on every call, holds the human-only queue and fails closed.
- **Warden:** can stop anything. It handles admission by pin, heartbeats, restarts and the kill switch.

## Product scoring (what helpers do for each candidate; not a declaration of our agents)
- Each candidate gets one scoring chunk per ASHA part: the canopy systems side, the canopy humanity side, business logic, lean_agile, knowledge_flow, field_values, agent_staff, social_value, earth and info_commons.
- Any helper can take any of these chunks. It reads that part's first-pass checks as data from build 2026-12-04.
- The verifier re-checks each score through a different helper and route.
- Products, makers and sellers are invented, so these are test readings of test data, not ASHA records of real products.
- Field_Values scores are shown as "claim, not attested". Earth will mostly read UNKNOWN, because stub maker documents rarely state it, and that is the honest result.

## Human steps
- A launch code is printed at `coshop up` and entered once per session. Each human-only step (stub buy, sign-in, address or card) then needs a typed confirm.
- Accepted risk: this proves someone at the terminal, not each person (review 2026-12-31). A passkey is the stronger path for a later release.
- One ask per basket item, sent by the verifier.

## Build-time dependencies (Lean and Agile: each with its need)
- Python 3 standard library.
- `cryptography`: Ed25519 signing, which the standard library lacks.
- WebLLM (pinned version, loaded only when the shopper picks it): the in-browser model.
- Ollama (already on the Mac): the local model, picked per run.
- Nothing else.

## Open questions for review
1. A passkey (WebAuthn) for approvals in 0.2 or with the Go capsules?
2. Log rotation and retention: none set at 0.1.
3. A route for a real maker or seller to contest a claim, once real feeds are considered (and only feeds whose terms allow it).
4. Whether a scoring chunk's result may lower an item in the shortlist, or only be shown beside it.

---
© 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI · Personal views from a private learning lab, not my employer's.
