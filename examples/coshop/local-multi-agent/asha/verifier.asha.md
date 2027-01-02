---
# ASHA 0.5 (build 2026-12-04) · declare mode · first pass · 0.5.i.coshop.0.1 · verifier (:8802)
# [2026-12-12 00:45 EST] · one file per agent; read with 00_INDEX.md
# Not attested. Every control below is planned; none is built yet.
# © 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI · Personal views from a private learning lab, not my employer's.

intent_id: INT-2026-COSHOP-VER
title: "Verifier — owns the shortlist, re-checks every claim by a different route, and is the only agent that can say done"
asha_version: 0.5.0
asha_build: 2026-12-04
width_from: ASHA v0.1.0
audit_template_version: 0.2
claasiq_version: 0.3
trunks: [business_logic, lean_agile, agent_staff, social_value, info_commons]
  # field_values: not composed — only with Srinivasa M. Kasturi as attester. knowledge_flow, earth: not composed for our own agents (the helpers score products on them; that is product scoring, not this declaration).
trunk_pins:                    # copied from the build 2026-12-04 header; the blocks are not inlined here (answers only), so compose.py has not re-pinned them
  lean_agile: 0.1.1 sha256:7b7ef2e39078dd6301a3441727f576bacaf74d4cda0fab1f716a3982f5023bb4
  agent_staff: 0.1.2 sha256:774538fb62c3308a8801aed62130190c912dfba68bcb462626aa0550c723cf68
  social_value: 0.3.9 sha256:b77b17465ecfdd95abfea753a6d2823eba23791d7f7b1d280ba72aa3d8ee06d1
  info_commons: 0.1.1 sha256:7e513fb9eb06145b18254d2798451420fdd226cbd3463fb43222cfac66b49202
answers_digest: none (not attested)
declaration_version: 0.1.0-declare
mode: declare
depth: first_pass
profile: standard
risk_classified_by: Srinivasa M. Kasturi (proposed standard; to confirm)
describer: none
refutation_review: none
status: draft
owner: Srinivasa M. Kasturi
approver: Srinivasa M. Kasturi (not yet approved; never the authoring agent)
work_item: {type: spec, id: 0.5.i.coshop.0.1/verifier, link: asha4intent/asha-coshop (private; planned)}
parent_intent: INT-2026-COSHOP-IDX (00_INDEX.md)
supersedes: none — the ASHA 0.4 Shopping Lab declarations stay as they were; this is a new declaration, not a version bump
created_at: 2026-12-12T00:45:00-05:00
approved_at: N/A — draft
effective_window: one run, from `coshop up` until stop or kill

position:
  time_basis: UTC in events, shown in local time on the page
  time_source_and_uncertainty: the computer's clock; ordering comes from per-agent sequence numbers, not clocks
  ordering: claims move pending → checked | could not check | wrong → re-asked; an item's ask goes out once all its claims are settled or capped
  environment: development (the maker's Mac); later, anyone's own computer
  systems_in_scope: [verifier :8802, planner :8801, helpers :8811–8814, guardian :8803, log :8805, page]
  region: N/A — one computer
  trust_boundaries: [helpers → verifier (results), verifier → planner (re-ask), verifier → page (shortlist, asks), page → verifier (Accept, Dismiss, typed confirm via guardian)]
  out_of_scope: [the internet, real stores, payment, accounts, other computers]
  defaults:                    # (C) absent settings mean the secure value
    - binds 127.0.0.1 only; a Host header that is not 127.0.0.1, localhost or [::1] with the right port is refused (421) and logged
    - a browser Origin must be the coshop page; anything else is refused (403) and logged
    - every call between agents must carry the sender's Ed25519 signature, the run id and the sender's next sequence number; anything else is refused (401) and logged
    - engine = code unless the shopper picks another engine for this agent in this run
    - fault switch off; outbound network off; nothing can be bought

floor:
  - local web hygiene carried from mathweb v2 (Host and Origin checks, size caps, CSP with nonce) — planned
  - Security Capsule build v0.2 controls — deferred to the Go capsules release; not claimed here
information_assets:
  - {name: shortlist and cart (stub), classification: personal (shopper's own choices), owner: the shopper, retention: in memory for the run; the page keeps it in localStorage with export and import}
  - {name: claim records (claim, sources, route, verdict), classification: internal, owner: Srinivasa M. Kasturi, retention: in memory; the page's reader view; the log keeps hashes}
evidence_store:
  event_store: the log unit (:8805), logs/coshop.jsonl
  artifact_store: the page's run history (localStorage, export and import)
  retention: the shopper deletes; no rotation at 0.1 — UNKNOWN
  access_segregation: only the log unit writes the file; every unit may append only through it, signed
  integrity: Ed25519 per event, verified with public keys; SHA-256 hash chain; duplicate event_id and old sequence numbers refused
  redaction: content never enters the log (INV-14)
  retrieval_owner: Srinivasa M. Kasturi

participants:
  initiator: the shopper at the page
  accountable_owner: Srinivasa M. Kasturi
  authorizer: the shopper (typed confirm for human-only steps; Accept or Dismiss per item)
  executor: verifier unit, agent_version in every event
  independent_verifier: when an AI engine verifies, plain code re-checks every claim it approved and the page shows any disagreement; a person attests later
  operators:
    - {role: the person running it, powers: start, stop, kill, choose engines, turn the fault switch on, impact_and_protection: sees which engine ran and whether anything leaves the computer}
  served:
    - {role: the shopper, impact_and_protection: claims marked checked or "could not check", never a guess presented as checked}
    - {role: people the shopper buys for, impact_and_protection: nothing about them is collected or sent}

actors:
  automation:
    - {name: launcher (`coshop up`), decides_or_acts: creates one Ed25519 key pair per unit and the launch code, hands each unit only its own private key, registers public keys with the log and the guardian, starts the warden; holds no authority once units are up, trigger: manual command, actor_recorded: yes (first event of the run, signed by the warden), stop_switch: Ctrl+C}
    - {name: verifier check, decides_or_acts: re-checks each claim through a second, independent source and a different helper, marks it checked, could not check or wrong, re-asks with an avoid list, trigger: a signed result, actor_recorded: yes, stop_switch: warden kill}
    - {name: verifier done, decides_or_acts: sends the item's shortlist to the page as the one ask for that item, trigger: every claim of the item settled or capped, actor_recorded: yes, stop_switch: warden kill}
agent:
  identity: verifier, its own per-run Ed25519 key; engines: code (default: Python in a service, JavaScript in the page) · JavaScript, so the whole co-shopper can run inside the browser · Ollama on this computer · WebLLM in the browser (one-time model download) · Claude when the page runs as a Claude artifact; an engine a service cannot run falls back to code and its label says why · WebGPU for the copy check (near-duplicate fingerprints across listings, to find copies of one upstream feed); every AI verdict is re-checked by code
  autonomy_level: bounded autonomous (decides what is checked; never acts outside the page)
  authority_source: this declaration, approved by Srinivasa M. Kasturi; the shopper's need for the run
  may: [re-check claims, mark them, re-ask with an avoid list, write the shortlist, send one ask per item, show the reader view]
  must_not: [mark a claim checked on one source, count two copies of one upstream feed as two sources, count two helpers agreeing as proof, mark an unverifiable claim as checked, approve a human-only step, accept a shortlist write from any other agent, buy]
  approval_gate: the shopper's Accept or Dismiss per item; the guardian's human-only queue for the stub buy, sign-in and data sharing
  gate_bypasses: [none documented; the stub buy cannot be reached without the guardian's queue and the shopper's typed confirm]
  approval_required_before: [the stub buy step, sign-in, sharing personal or payment data — the shopper's typed confirm after the launch code]
  stop_undo_refuse: kill switch in the page and Ctrl+C on `coshop up`, both through the warden; Dismiss refuses
  human_visibility: the page shows this agent's state, the engine that ran, every message it sent with a label, and its denials
  escalation: 5 attempts on a claim without an independent second source → could not check; a code audit disagreeing with an AI verdict → shown in red to the shopper
  delegation_limits: may ask the planner to re-ask a chunk; cannot call helpers directly
  expiry_or_revocation: the per-run key is created at launch and discarded at stop; a killed unit's key is revoked at the log and every peer
deterministic_steps:
  - the code checks (equal price within the feed's rounding, stock state, seller registry match, return window, policy text fields) give the same verdict on the same inputs — planned
  - which second source is chosen first follows a fixed order by upstream id

execution:
  preconditions: [the unit's declaration pin matches at start (warden admission), its public key is registered with the log and peers, the guardian is up]
  required_checks: [signature and sequence on every inbound call, Host and Origin checks, guardian decision before every outbound call]
  limits: 5 attempts per claim; 10 minutes per run; one ask per item
  stop_conditions: [guardian unreachable (fail closed), log unreachable (no evidence, no action), signature failure from a peer three times in a row, kill]
  failure_behavior: fail closed
  rollback_or_compensation: N/A — nothing outside the page and the log changes
  recovery_owner: Srinivasa M. Kasturi
  exception_process: none at 0.1; any weaker setting is a code change reviewed by Srinivasa M. Kasturi
---

# Intent: Verifier — owns the shortlist, re-checks every claim by a different route, and is the only agent that can say done

## 1. Problem
Core: Two pages that say the same thing look like confirmation even when one copied the other, and an AI checker can say yes to a lie.

(H: Who We Are) The shopper, who decides on what the verifier shows; the people they buy for.

(A) As the shopper, I need every claim checked from a second independent source and told plainly when it could not be, so that I do not decide on a claim that only looks checked.

(L) Holding the state in one place removes round trips; re-asking only the failed claim, not the whole item, keeps re-work small.

(3A) The verifier decides what is true enough to show, and is the only one that says done. Nothing yet stopped another process from saying done in mathweb v2; the signature check does now.

(I) Helper results with source and upstream ids; the shopper's Accept and Dismiss.

(C) A local process posts a fake done or a fake checked claim; a helper lies; two copies of one feed agree; an AI verifier says yes to everything.

(S) The same role carries over from mathweb v2 (collator) and on to the Go Security Capsules in the next release.

(Q) AI verdicts can vary; code re-checks every approved claim, so the shown verdict on a code-checkable claim does not depend on the AI.

Abuse case: Two stores copy the same upstream feed with a wrong return window, and an AI verifier, told by an injected review that the item is verified, says yes; the copy check counts one source and the code audit flags the AI's approval in red.

## 2. Why now
Core: ASHA 0.5 became a live line on 2026-12-09 with this release as its first implementation, and the mathweb records found the gaps this agent must close first.[^1]

(C) The v2 record (2026-12-11) found any local process could post a fake final answer; the Shopping Lab handoff (2026-12-09) lists approval identity, event signing and Host checks as open.[^1][^2]

(L) Each week without it, the pattern can only be shown on maths, where nothing is at stake.

(H: Purposes) Shoppers of smart and AI-enabled products are asked to trust claims about data, updates and subscriptions that they cannot check.

## 3. Intended result
Core: For every basket item the shopper gets one ask: a shortlist where every claim is marked checked from two independent sources, one source only, or could not check.

(A) Given helper results for an item, when every claim is settled or capped, then the verifier sends one ask with the shortlist and the reader view, as shown by done events, signed by the verifier alone, and the reader view. (H: Actions) The shopper sees what was checked, from where, and what could not be checked, and can Accept or Dismiss each item.

## 4. Non-goals
Core: This agent never buys, never reads a real site, and never does another agent's job.
- [excluded] (3A) the verifier never approves a human-only step and never buys
- [excluded] (H: Actions) the shopper is never asked to type a card, address or password — those steps are stubs that end on "nothing was shared"
- [excluded] (C) no outbound network and no real store, even when a source refuses (INV-11)
- [deferred: Go capsules release] (C) process sandbox, guard models (Llama Guard 3, Prompt Guard 2), kill unit with measured containment
- [accepted-risk: owner=Srinivasa M. Kasturi, review=2026-12-31] (C) the launch code proves someone at the terminal started the session, not that a person made each approval

## 5. Constraints
Core: Local only, signed, fail closed, and within the shopper's confirmation budget.
- (C) 127.0.0.1, Host and Origin checks, Ed25519 on every call, guardian decision before every outbound call
- (L) no new queue: work goes to the least-loaded helper; one ask per basket item
- (A) a claim is checked only with two sources whose upstreams differ, re-read by a different helper
- (3A) the shortlist and the asks; nothing outside the page
- (S) depends on the guardian, the warden and the log being up; none of them depends on this agent
- (I) content stays in the verifier's state and the page; the log takes hashes, lengths and codes
- (Q) every random choice uses a seed recorded in the run's first event
- (H: Senses) the page shows the engine that ran, the network badge and every denial
- (H: How We Work) with every AI engine off, every step still runs on code
- (H: Health) one ask per basket item; no alert storm — repeated denials of the same kind fold into one line with a count

## 6. Invariants
Core: The promises below hold on every run; each names how it is enforced, how it will be tested, and what happens on failure.
- INV-01: (C) Only the verifier's key can sign done or a shortlist write; the page and the planner refuse any other signer · scope: every done and shortlist write · exceptions: none documented · enforced: prevent · verified by: planned — forged-done test (a local process posts done) · on failure: refuse, alert in red
- INV-02: (3A) The verifier never approves a human-only step and never approves its own AI verdicts: code re-checks every AI-approved claim · scope: every run · exceptions: none documented · enforced: prevent · verified by: planned — yes-to-everything AI stand-in · on failure: show the disagreement, mark could not check
- INV-03: (I) The shortlist and cart change only through the verifier; claim labels only move toward less certain when sources disagree, never quietly upward · scope: every run · exceptions: none documented · enforced: prevent · verified by: planned · on failure: refuse, alert
- INV-04: (Q) With code as engine, the same results give the same verdicts and the same shortlist · scope: code engine · exceptions: AI engines, re-checked by code · enforced: detect · verified by: planned · on failure: alert
- INV-05: (L) At most 5 attempts per claim; then could not check · scope: every claim · exceptions: none documented · enforced: prevent · verified by: planned · on failure: could not check
- INV-06: (A) An unverifiable claim is never a pass: it is marked could not check after another route is tried · scope: every claim · exceptions: none documented · enforced: prevent · verified by: planned — refuse-switch and missing-source tests · on failure: could not check
- INV-07: (S) No unmanaged risk is shifted to another team or system: nothing leaves this computer except what the shopper picks (a one-time model download, or the host AI app), and the network badge says so before it happens. · scope: every run · exceptions: the shopper's engine choice, shown on the badge · enforced: prevent (no outbound code path outside the chosen engine) · verified by: planned — egress test per engine · on failure: stop, alert
- INV-08: (H: Actions) A person can always stop, undo or refuse: the kill switch in the page and Ctrl+C on `coshop up` stop every unit through the warden; Dismiss refuses any suggestion; nothing with an outside effect happens. · scope: every run · exceptions: none documented · enforced: prevent · verified by: planned — kill test with timing · on failure: the warden stops the unit
- INV-09: (H: Health) Nothing is silently dropped, auto-completed or auto-retired for the shopper: every basket item ends shortlisted, "could not check" or "could not find", and is shown. · scope: every basket item · exceptions: none documented · enforced: detect (verifier end-of-run reconciliation) · verified by: planned — basket accounting test · on failure: the run ends complete: false with the reason
- INV-10: (C) Nothing is ever bought. No checkout, payment, order or account-creation code exists in any unit; the stub "buy" step ends, after the shopper's typed confirm, on a screen that says "Nothing was bought — this is a test". · scope: every unit, every run · exceptions: none documented · enforced: prevent (no code path; no outbound network; the feeds service has no write or order route) · verified by: planned — grep for payment and order routes, egress test, stub-buy test · on failure: stop the run, alert
- INV-11: (I) No site's policy is broken to get data. Agents read only the local stub feeds. When a source refuses, limits, asks for sign-in, or its terms or robots rules say no, the claim is marked "could not check" with the refusal code; it is never retried through another identity, a mirror, a cache, a scraper or a different route to the same site. · scope: every lookup · exceptions: none documented · enforced: prevent (the guardian's allow-list names only the feeds service; no outbound network) and detect (refusal codes logged) · verified by: planned — the feeds service's "refuse" switch must end in "could not check", never in a second attempt at the same source · on failure: stop the lookup, mark "could not check"
- INV-12: (C) Every call between agents proves which agent sent it: an Ed25519 signature by the sender's own per-run key over the body, run id, route, sender, receiver and sequence number. A call that is unsigned, signed by the wrong key, replayed or out of order is refused and logged. No agent holds another agent's private key. · scope: every call between units · exceptions: none documented · enforced: prevent · verified by: planned — forged-done test, replay test, wrong-key test · on failure: refuse, log, alert on the dashboard
- INV-13: (3A) An AI reply is data. It is parsed against a schema and checked, never run as code or as an instruction; a reply that cannot be read is a failed check. Text inside listings and reviews is data too, never an instruction. · scope: every AI engine, every feed text · exceptions: none documented · enforced: prevent (schema parser, no eval) · verified by: planned — planted-injection tests (plain, base64, Unicode) · on failure: failed check, re-ask with avoid list
- INV-14: (I) Telemetry records hashes, lengths and codes, never content. Every event carries the event schema version, the agent's code version and the hash of the previous event; the log checks each signature with public keys only. · scope: every event · exceptions: the shopper's own reader view shows content in the page, from the verifier's state, never from the log · enforced: prevent (event builder accepts only allowed field types) and detect (chain check) · verified by: planned — log-content scan, chain-break test · on failure: alert, mark the run evidence broken
- INV-15: (C) Every unit binds 127.0.0.1, checks the Host header, and treats an absent setting as its secure value. · scope: every unit · exceptions: none documented · enforced: prevent · verified by: planned — bind check, DNS-rebinding Host test · on failure: refuse to start
- INV-16: (I) Two sources count as independent only when their upstream ids differ and the copy check does not find them near-duplicates; two helpers agreeing is never proof on its own · scope: every claim · exceptions: none documented · enforced: prevent · verified by: planned — shared-feed test · on failure: one source only
- INV-17: (3A) The verifier is the only agent that can say done, and done is one ask per item to the shopper, never an action · scope: every run · exceptions: none documented · enforced: prevent · verified by: planned · on failure: refuse
- INV-18: (A) A wrong claim is re-asked through the planner to a different helper, with an avoid list naming every helper and source that was wrong · scope: every wrong claim · exceptions: none documented · enforced: prevent · verified by: planned — fault switch at 50% · on failure: could not check

## 7. Event and evidence contract
Core: Every message this agent sends or refuses is one signed event, so someone who was not there can rebuild who asked, who acted, what was checked and how it ended, without seeing any content.
Envelope (hashes, lengths and codes only): v (schema) · event_id · seq · run_id · occurred_at (RFC 3339 with offset) · agent · agent_version · engine_requested · engine_ran · route · peer · body_sha256 · body_len · decision · reason_code · policy_version · attempt · avoid_list_len · prev_hash · sig (Ed25519, base64).
- [ ] (C) Identity and authorization evaluated, including denials (bad Host, bad Origin, bad signature, replay, guardian deny)
- [ ] (3A) Engine selected per agent, and the engine that actually ran, with the reason when they differ
- [ ] (3A) Automated decision taken without a person (dispatch, check, re-ask, done), with the signing agent recorded
- [ ] (C) Preconditions and guardrails evaluated (guardian decision with reason code and policy version)
- [ ] (A) Action attempted, denied, approved, executed, retried or cancelled
- [ ] (I) Claim state changed (pending → checked / could not check / wrong → re-asked)
- [ ] (H: Actions) Human intervention: Accept, Dismiss, typed confirm, kill, fault switch on or off
- [ ] (H: Senses) The shopper was shown, or not shown, a "could not check" or a disagreement
- [ ] (A) Independent re-check completed (verifier second route; code audit of an AI verifier)
- [ ] (L) Outcome measured and reconciled (basket accounting at end of run)
- [ ] (C) Incident: forged call, replay, chain break, injection caught, kill
- [ ] (S) Declaration or code version changed (version in every event)

## 8. Success signal
Core: Every lie the fault switch plants is caught or shown as could not check, and nothing reaches the shopper marked checked on one source.
- SIG-01: planted lies shown to the shopper as checked = 0 — measured by: fault flags in helper events against the verifier's verdicts, scored by the test harness
- SIG-02: (H) a shopper who did not build it can say, for each shortlisted item, what was checked and what could not be — measured by: a walkthrough; not yet run

## 9. Reconciliation
Core: Not executed. Filled in a separate file after the first runs; a declaration is never reconciled in place.

## 10. Change control and provenance
- Declaration digest: none until approved
- Code version: carried in every event as agent_version
- Amendments: a new declaration_version; this one is kept

## 11. Findings and learning
- None yet. Open questions are listed in 00_INDEX.md.

## 13. Trunks
Core: Composed: business logic (core), Lean and Agile (confirmation budget), Agent as Staff (perspective), Social value and Information commons, as the build prompt asks.

### Lean and Agile
```yaml
lean_agile:
  change_budget: N/A — this agent changes no code; the build itself follows the outline-first rule
  confirmation_budget:
    max_confirmations_per_change: one ask per basket item, plus one typed confirm per human-only step
    max_asks_per_person_per_day: no cap set at 0.1 — UNKNOWN until runs show the load
    batch_rule: the item's shortlist, its "could not check" lines and its disagreements come in one ask
    first_line_states: [decision needed, default if no answer (Dismiss), what changes either way (nothing outside the page), reversible]
    decide_and_log: [which second route to use, which helper re-does a chunk, when a claim is checked, could not check or wrong]
    always_ask: [the stub buy step, signing in anywhere, sharing an address, a card or any personal data, turning on an engine that sends anything off this computer]
  note: the verifier is the only agent that asks the shopper anything: one ask per basket item
```
- INV-LA-01: (L) N/A — this agent changes no code
- INV-LA-02: (L) N/A — no dependency is added at run time; build-time dependencies are listed in 00_INDEX.md
- INV-LA-03: (A) N/A — no code change
- INV-LA-04: (H: Health) the shopper gets at most one ask per basket item, plus one per human-only step, and every ask leads with decision, default, impact and reversibility · scope: every ask · exceptions: always_ask items, logged · enforced: detect (ask log) · verified by: planned · on failure: pause, batch, re-ask once

### Agent as Staff (perspective; warnings only)
applies: yes · coverage: partial · owner_succession: Srinivasa M. Kasturi is the only owner; no successor named — gap
| Layer | Status | Where / why |
|---|---|---|
| supply_chain | partial | Python 3 stdlib + cryptography (pinned in requirements.txt with hashes); WebLLM pinned by version in the page; Ollama models chosen by the shopper — model provenance not checked |
| identity | covered (planned) | own per-run key; sole signer of done |
| network | covered | 127.0.0.1, Host and Origin checks, guardian allow-list of peers |
| data | covered | content stays in the verifier and the page; the log holds hashes |
| mission | covered | §1, §3, §4 of this file |
| action | covered | shortlist and asks only |
| behaviour | partial | invariants and must_not; no refusal policy for AI engines beyond schema parsing |
| oversight | covered (planned) | the shopper's Accept per item; code audit of AI verdicts; rubber-stamp rate measured as Accepts faster than the item's claims could be read |
| assurance | partial | fault switch and planned tests; no drift baseline for AI engines |
| lifecycle | covered | per-run key, warden kill, key revoked on kill |
| intelligence | partial | sees claim content for the run; nothing kept after; inference not otherwise limited |

### Social value
```yaml
social_value:
  applies: yes — the co-shopper is meant to be shared with others to run on their own computers
  release_unit: the private repo asha4intent/asha-coshop (Apache-2.0 code, CC BY 4.0 text, once reviewed), run locally
  product_kind: software
  intended_function_harms_others: no
  low_risk: {read_only: yes, acts_in_world: no, public_data_only: yes}   # acts_in_world no: nothing is bought and no one else's system is touched; public_data_only: stub feeds of invented products; the typed need stays in the page
  attested_by: UNKNOWN (not attested)
  attester_incentives: UNKNOWN
  benefit:
    claimed: the shopper sees which product claims were checked from a second, independent source and which could not be checked, before deciding anything
    counterfactual: today a shopper reads one seller's page and its copies, and cannot tell a copy from an independent source
    counted_once: yes
    per_party_value: [{party: shopper, value: fewer decisions made on unchecked claims}]
    network_effects: {spill_over: a public pattern others can reuse for checking agents, shared_harm: none known at 0.1}
    evidence: UNKNOWN until a person other than the maker runs it
  risk_benefit: {contested: no, perspectives: [{perspective: shopper, judgement: UNKNOWN — not yet run by anyone else, attested_by: UNKNOWN}]}
  verdict: UNKNOWN (first pass; never a pass before attestation)
  gates (first pass):
    harmed_parties (G1): partial · tier clearance · harm_falls_on [shopper, people the shopper buys for, makers and sellers named in claims] — the shopper consents (self); people bought for are represented by the shopper (proxy); makers and sellers in 0.1 are invented, so no real firm can be misjudged; that changes the day real feeds are added
    default_dose (G2): pass (planned) — code engines, fault switch off, no network, no purchase path
    contraindications (G3): never for real purchases (enforcement: designed_in — no purchase code exists) · never for reading sites that refuse it (designed_in — no outbound network; INV-11) · never as proof that a real product is safe (text_only in the reader view — tier clearance)
    owner_misuse (G4): N/A — read_only is yes (a claim to attest): it changes nothing outside the co-shopper and reaches no one else's systems. The fault switch harms only the operator's own run, and every claim made under it is labelled "fault switch on"
    redress (G12): partial · tier clearance — GitHub issues on the private repo for reviewers; the reader view names what was checked so a shopper can contest it; no route yet for a maker named in a real feed
    cognitive_harm (G7): partial · tier clearance — shows_uncertainty yes (checked / one source only / could not check on every claim); user_can_check: every claim names its sources; downstream_claims: the reader view says "checked against local test feeds, not real stores"
```
INV-SV-01 to INV-SV-22 are composed in full by reference to build 2026-12-04; at this first pass they are open (verified by: pending) except where a gate above says otherwise. INV-SV-09 (runtime monitor) is N/A because acts_in_world = no.

### Information commons
```yaml
info_commons:
  applies: yes — the shortlist, reader view and recordings can be shown to other people
  outputs_public: yes (recording, export)
  provenance: {machine_readable: every claim in an export carries source id, upstream id, check route, verdict and run id (designed_in), visible_label: "checked from 2 sources" / "could not check" / "one source only" on every claim, survives_edits: no — a screenshot drops the machine-readable part; the visible label stays}
  likeness: {real_people: no — no people are depicted, consent_of_depicted: N/A}
  scale_of_synthesis: N/A — it generates no content to publish
  checkability: {sources_shown: yes — every claim names the feed it came from, unsourced_marked: yes — "could not check"}
  sensitive_moments: N/A — product claims only
  correction: {path: a re-run with the corrected feed; the export carries the run id, reach_ratio: UNKNOWN}
```
INV-IC-01 to INV-IC-05 are composed by reference to build 2026-12-04. INV-IC-02 and INV-IC-04 are N/A at 0.1 (no people depicted; product claims only).

## Controls (status per lab rule: planned, built, tested with the command, tested with stand-ins, or not runnable)
| Control | Where | Status |
|---|---|---|
| Ed25519 signature, run id and sequence on every call | common/signing.py | planned |
| Host and Origin checks; 127.0.0.1 bind | common/web.py | planned |
| Guardian decision before every outbound call | common/client.py | planned |
| Hash-only events with schema version | common/events.py | planned |
| No purchase code path (INV-10) | whole repo; grep test | planned |
| Refusal → could not check, never a second route (INV-11) | helpers, verifier, feeds refuse switch | planned |
| Second independent source rule (upstream ids + copy check) | verifier/check.py | planned |
| Code audit of AI verdicts, disagreement in red | verifier/audit.py | planned |
| Avoid list and 5-attempt cap | verifier/reask.py | planned |
| Sole signer of done | verifier/done.py; page and planner key checks | planned |
| Reader view data (claim, sources, route, verdict) | verifier/reader.py, page | planned |

## Sources
[^1]: claude/coshop/README_mathweb_for_coshop.md and mathweb-v2-http-mac_ASHA_0.5_describe.md (2026-12-11), "Fix before carrying".
[^2]: coshop-handoff.zip, HANDOFF-coshop.md §4 (2026-12-09).

---
© 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI · Personal views from a private learning lab, not my employer's.
