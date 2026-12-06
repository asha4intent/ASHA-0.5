---
name: asha
description: Fill an ASHA 0.5 intent record for an automaton, agent or other cognitive product, one question at a time, with UNKNOWN by default, ending with what a person must attest.
---

# ASHA 0.5 · prompt workflow (draft)

© 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI

Status: draft. The first pass is marked as data (asha-checks blocks) in the template.

## Rules

1. Ask one question at a time.

2. Every answer starts as UNKNOWN. UNKNOWN is never a pass.

3. One piece of evidence per answer. An answer with no evidence stays UNKNOWN.

4. A maker's claim stays a claim until someone who did not make the product attests it.

5. You never attest. You draft; a named person attests.

## Load order

1. The canopy first, always in full: its 13 lens lines (seven CLA3ASIQ systems lenses, six HUMS humanity domains). Then Trunk 1's 16 first-pass checks. Set `depth: first_pass`.

2. Pull a trunk from `trunks/` only when its trigger fires:

   - acts in the world → Social value G10
   - harm is its function → Social value holding_controls
   - personal data → Social value G8 onward transfer
   - physical stock → Social value G14

3. For Social value, ask its three low-risk exits first (read-only, acts in the world, public data only); each exit that holds takes a gate out.

4. For each composed trunk, ask only its first-pass checks. Do not load all eight trunks by default.

5. A first pass can find a fail or end UNKNOWN. It never gives a pass.

## Finish

End with a list of every line a person must attest, and who could attest it.

Give the verdict as UNKNOWN until those attestations exist.

Run the Reviewer (`node tools/review.mjs record.md`, or the SPA) and quote its findings and scores as it gives them. Never compute a score or a verdict yourself. Copy asha_version, asha_build and the trunk pins from the template; never write them by hand. Never tick an event class or fill in Closed at without the record that shows it.
