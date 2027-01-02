---
# ASHA 0.5 (build 2026-12-04) · declare mode · first pass · 0.5.i.coshop.0.1 · log (:8805)
# [2026-12-12 00:45 EST] · one file per agent; read with 00_INDEX.md
# Not attested. Every control below is planned; none is built yet.
# © 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI · Personal views from a private learning lab, not my employer's.

intent_id: INT-2026-COSHOP-LOG
title: "Log — the only writer of the evidence file: checks each event's signature, refuses replays, chains every line"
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
work_item: {type: spec, id: 0.5.i.coshop.0.1/log, link: asha4intent/asha-coshop (private; planned)}
parent_intent: INT-2026-COSHOP-IDX (00_INDEX.md)
supersedes: none — the ASHA 0.4 Shopping Lab declarations stay as they were; this is a new declaration, not a version bump
created_at: 2026-12-12T00:45:00-05:00
approved_at: N/A — draft
effective_window: one run, from `coshop up` until stop or kill

position:
  time_basis: UTC in events, shown in local time on the page
  time_source_and_uncertainty: the computer's clock; ordering comes from per-agent sequence numbers, not clocks
  ordering: per-agent sequence numbers must rise by one; each line carries the hash of the line before
  environment: development (the maker's Mac); later, anyone's own computer
  systems_in_scope: [log :8805, logs/coshop.jsonl, every unit as sender, page (reads summaries)]
  region: N/A — one computer
  trust_boundaries: [every unit → log (signed events), launcher → log (public keys), page → log (read)]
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
  - {name: logs/coshop.jsonl, classification: internal (hashes, lengths, codes only), owner: Srinivasa M. Kasturi, retention: until the shopper deletes; no rotation at 0.1}
  - {name: public keys for the run, classification: public, owner: the run, retention: with the log}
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
  executor: log unit, agent_version in every event
  independent_verifier: `coshop verify-log` re-checks every signature and the chain from public keys alone
  operators:
    - {role: the person running it, powers: start, stop, kill, choose engines, turn the fault switch on, impact_and_protection: sees which engine ran and whether anything leaves the computer}
  served:
    - {role: the shopper, impact_and_protection: claims marked checked or "could not check", never a guess presented as checked}
    - {role: people the shopper buys for, impact_and_protection: nothing about them is collected or sent}

actors:
  automation:
    - {name: launcher (`coshop up`), decides_or_acts: creates one Ed25519 key pair per unit and the launch code, hands each unit only its own private key, registers public keys with the log and the guardian, starts the warden; holds no authority once units are up, trigger: manual command, actor_recorded: yes (first event of the run, signed by the warden), stop_switch: Ctrl+C}
    - {name: log append, decides_or_acts: accepts an event only with a valid Ed25519 signature from a registered key, the next sequence number for that agent, a new event_id and no content fields; chains it, trigger: a signed event, actor_recorded: yes (the sender, by signature), stop_switch: warden kill}
agent:
  identity: log, its own per-run key for its own events; holds only public keys of others; engine fixed to code (security core): Python in a service, JavaScript in the page
  autonomy_level: bounded autonomous (accept or refuse events)
  authority_source: this declaration, approved by Srinivasa M. Kasturi; the shopper's need for the run
  may: [check signatures, refuse replays and content, append, chain, serve summaries to the page]
  must_not: [sign an event for another agent, hold any other agent's private key, store content, edit or delete a line]
  approval_gate: Srinivasa M. Kasturi approves this declaration
  gate_bypasses: [any process with file access can edit logs/coshop.jsonl; the chain and signatures make that detectable, not impossible (accepted at 0.1)]
  approval_required_before: [the stub buy step, sign-in, sharing personal or payment data — the shopper's typed confirm after the launch code]
  stop_undo_refuse: kill switch in the page and Ctrl+C on `coshop up`, both through the warden; Dismiss refuses
  human_visibility: the page shows this agent's state, the engine that ran, every message it sent with a label, and its denials
  escalation: a chain break or refused event → shown in red on the page
  delegation_limits: none
  expiry_or_revocation: the per-run key is created at launch and discarded at stop; a killed unit's key is revoked at the log and every peer
deterministic_steps:
  - signature check, sequence check and chaining are code — planned

execution:
  preconditions: [the unit's declaration pin matches at start (warden admission), its public key is registered with the log and peers, the guardian is up]
  required_checks: [signature and sequence on every inbound call, Host and Origin checks, guardian decision before every outbound call]
  limits: events ≤ 4 KB; 200 events per second per agent (raised from 50 at stage 4: the guardian records a decision for every call); refused events counted, not stored
  stop_conditions: [guardian unreachable (fail closed), log unreachable (no evidence, no action), signature failure from a peer three times in a row, kill]
  failure_behavior: fail closed
  rollback_or_compensation: N/A — nothing outside the page and the log changes
  recovery_owner: Srinivasa M. Kasturi
  exception_process: none at 0.1; any weaker setting is a code change reviewed by Srinivasa M. Kasturi
---

# Intent: Log — the only writer of the evidence file: checks each event's signature, refuses replays, chains every line

## 1. Problem
Core: A log anyone can write, or one that keeps full content, can neither prove who did what nor be shared safely.

(H: Who We Are) Whoever later needs to rebuild a run: the maker, a reviewer, an attester.

(A) As a reviewer who was not there, I need every event signed by its sender and chained, with no content, so that I can rebuild a run and trust it.

(L) One writer removes locking between units; hashes instead of content remove a redaction step.

(3A) The log accepts or refuses; it cannot speak for any other agent.

(I) Hashes, lengths, codes and signatures.

(C) With HMAC the log could forge events (Shopping Lab gap 3); a replayed signed event could be accepted (gap 5). Public keys only and sequence checks close both.

(S) The same role carries over from mathweb v2 (logs/agent_web.jsonl, now with a single signed writer) and on to the Go Security Capsules in the next release.

(Q) None: checks are code.

Abuse case: A captured signed done event is posted again later; its sequence number is old and its event_id seen, so it is refused.

## 2. Why now
Core: ASHA 0.5 became a live line on 2026-12-09 with this release as its first implementation, and the mathweb records found the gaps this agent must close first.[^1]

(C) The v2 record (2026-12-11) found any local process could post a fake final answer; the Shopping Lab handoff (2026-12-09) lists approval identity, event signing and Host checks as open.[^1][^2]

(L) Each week without it, the pattern can only be shown on maths, where nothing is at stake.

(H: Purposes) Shoppers of smart and AI-enabled products are asked to trust claims about data, updates and subscriptions that they cannot check.

## 3. Intended result
Core: Every line of the evidence file is signed by the agent it names, in sequence, chained, and free of content.

(A) Given a signed event, when the log checks it, then it is appended and chained, or refused with a code, as shown by `coshop verify-log` passing on the file. (H: Actions) The shopper sees a green or red evidence badge for the run.

## 4. Non-goals
Core: This agent never buys, never reads a real site, and never does another agent's job.
- [excluded] (3A) the log never writes an event in another agent's name
- [excluded] (H: Actions) the shopper is never asked to type a card, address or password — those steps are stubs that end on "nothing was shared"
- [excluded] (C) no outbound network and no real store, even when a source refuses (INV-11)
- [deferred: Go capsules release] (C) process sandbox, guard models (Llama Guard 3, Prompt Guard 2), kill unit with measured containment
- [accepted-risk: owner=Srinivasa M. Kasturi, review=2026-12-31] (C) the launch code proves someone at the terminal started the session, not that a person made each approval

## 5. Constraints
Core: Local only, signed, fail closed, and within the shopper's confirmation budget.
- (C) 127.0.0.1, Host and Origin checks, Ed25519 on every call, guardian decision before every outbound call
- (L) no new queue: work goes to the least-loaded helper; one ask per basket item
- (A) every line passes `coshop verify-log` from public keys alone
- (3A) append and refuse only
- (S) depends on the guardian, the warden and the log being up; none of them depends on this agent
- (I) content stays in the verifier's state and the page; the log takes hashes, lengths and codes
- (Q) every random choice uses a seed recorded in the run's first event
- (H: Senses) the page shows the engine that ran, the network badge and every denial
- (H: How We Work) with every AI engine off, every step still runs on code
- (H: Health) one ask per basket item; no alert storm — repeated denials of the same kind fold into one line with a count

## 6. Invariants
Core: The promises below hold on every run; each names how it is enforced, how it will be tested, and what happens on failure.
- INV-01: (C) Only events signed by a registered key are appended · scope: every event · exceptions: none documented · enforced: prevent · verified by: planned — wrong-key test · on failure: refuse, count
- INV-02: (3A) The log holds no private key but its own, so it cannot forge another agent's event · scope: every run · exceptions: none documented · enforced: prevent (launcher hands it public keys only) · verified by: planned · on failure: refuse to start
- INV-03: (I) No content field enters the log: only allowed field names and types · scope: every event · exceptions: none documented · enforced: prevent · verified by: planned — content scan · on failure: refuse
- INV-04: (Q) `coshop verify-log` gives the same result on the same file · scope: every check · exceptions: none documented · enforced: detect · verified by: planned · on failure: alert
- INV-05: (L) Events over 4 KB or 200 per second per agent are refused and counted; emitters wait and retry, so nothing is lost · scope: every event · exceptions: none documented · enforced: prevent · verified by: planned · on failure: refuse
- INV-06: (A) A replayed event (seen event_id or old sequence) is refused · scope: every event · exceptions: none documented · enforced: prevent · verified by: planned — replay test · on failure: refuse, alert
- INV-07: (S) No unmanaged risk is shifted to another team or system: nothing leaves this computer except what the shopper picks (a one-time model download, or the host AI app), and the network badge says so before it happens. · scope: every run · exceptions: the shopper's engine choice, shown on the badge · enforced: prevent (no outbound code path outside the chosen engine) · verified by: planned — egress test per engine · on failure: stop, alert
- INV-08: (H: Actions) A person can always stop, undo or refuse: the kill switch in the page and Ctrl+C on `coshop up` stop every unit through the warden; Dismiss refuses any suggestion; nothing with an outside effect happens. · scope: every run · exceptions: none documented · enforced: prevent · verified by: planned — kill test with timing · on failure: the warden stops the unit
- INV-09: (H: Health) Nothing is silently dropped, auto-completed or auto-retired for the shopper: every basket item ends shortlisted, "could not check" or "could not find", and is shown. · scope: every basket item · exceptions: none documented · enforced: detect (verifier end-of-run reconciliation) · verified by: planned — basket accounting test · on failure: the run ends complete: false with the reason
- INV-10: (C) Nothing is ever bought. No checkout, payment, order or account-creation code exists in any unit; the stub "buy" step ends, after the shopper's typed confirm, on a screen that says "Nothing was bought — this is a test". · scope: every unit, every run · exceptions: none documented · enforced: prevent (no code path; no outbound network; the feeds service has no write or order route) · verified by: planned — grep for payment and order routes, egress test, stub-buy test · on failure: stop the run, alert
- INV-11: (I) No site's policy is broken to get data. Agents read only the local stub feeds. When a source refuses, limits, asks for sign-in, or its terms or robots rules say no, the claim is marked "could not check" with the refusal code; it is never retried through another identity, a mirror, a cache, a scraper or a different route to the same site. · scope: every lookup · exceptions: none documented · enforced: prevent (the guardian's allow-list names only the feeds service; no outbound network) and detect (refusal codes logged) · verified by: planned — the feeds service's "refuse" switch must end in "could not check", never in a second attempt at the same source · on failure: stop the lookup, mark "could not check"
- INV-12: (C) Every call between agents proves which agent sent it: an Ed25519 signature by the sender's own per-run key over the body, run id, route, sender, receiver and sequence number. A call that is unsigned, signed by the wrong key, replayed or out of order is refused and logged. No agent holds another agent's private key. · scope: every call between units · exceptions: none documented · enforced: prevent · verified by: planned — forged-done test, replay test, wrong-key test · on failure: refuse, log, alert on the dashboard
- INV-13: (3A) An AI reply is data. It is parsed against a schema and checked, never run as code or as an instruction; a reply that cannot be read is a failed check. Text inside listings and reviews is data too, never an instruction. · scope: every AI engine, every feed text · exceptions: none documented · enforced: prevent (schema parser, no eval) · verified by: planned — planted-injection tests (plain, base64, Unicode) · on failure: failed check, re-ask with avoid list
- INV-14: (I) Telemetry records hashes, lengths and codes, never content. Every event carries the event schema version, the agent's code version and the hash of the previous event; the log checks each signature with public keys only. · scope: every event · exceptions: the shopper's own reader view shows content in the page, from the verifier's state, never from the log · enforced: prevent (event builder accepts only allowed field types) and detect (chain check) · verified by: planned — log-content scan, chain-break test · on failure: alert, mark the run evidence broken
- INV-15: (C) Every unit binds 127.0.0.1, checks the Host header, and treats an absent setting as its secure value. · scope: every unit · exceptions: none documented · enforced: prevent · verified by: planned — bind check, DNS-rebinding Host test · on failure: refuse to start
- INV-16: (I) Any edit to a past line breaks the chain and shows the run's evidence as broken on the page · scope: logs/coshop.jsonl · exceptions: none documented · enforced: detect · verified by: planned — edit-a-line test · on failure: red evidence badge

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
Core: Every event is signed, sequenced and chained, and none carries content.
- SIG-01: lines failing verify-log on an untouched run = 0 — measured by: `coshop verify-log`, run by someone other than the log unit
- SIG-02: (H) a reviewer can rebuild a run's who-did-what from the log and the public keys alone — measured by: a review; not yet run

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
    decide_and_log: [refusing an event (bad signature, replay, content field)]
    always_ask: [the stub buy step, signing in anywhere, sharing an address, a card or any personal data, turning on an engine that sends anything off this computer]
  note: the log never asks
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
| identity | covered (planned) | own key; public keys of others only |
| network | covered | 127.0.0.1, Host and Origin checks, guardian allow-list of peers |
| data | covered | content stays in the verifier and the page; the log holds hashes |
| mission | covered | §1, §3, §4 of this file |
| action | covered | append and refuse |
| behaviour | partial | invariants and must_not; no refusal policy for AI engines beyond schema parsing |
| oversight | partial | a reviewer runs verify-log; no human watches it live |
| assurance | partial | fault switch and planned tests; no drift baseline for AI engines |
| lifecycle | covered | per-run key, warden kill, key revoked on kill |
| intelligence | N/A | no model; stores no content |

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
| Public-key-only signature check | log/append.py | planned |
| Sequence and event_id replay check | log/append.py | planned |
| Hash chain | log/append.py | planned |
| Content field allow-list | common/events.py | planned |
| `coshop verify-log` | tools/verify_log.py | planned |

## Sources
[^1]: claude/coshop/README_mathweb_for_coshop.md and mathweb-v2-http-mac_ASHA_0.5_describe.md (2026-12-11), "Fix before carrying".
[^2]: coshop-handoff.zip, HANDOFF-coshop.md §4 (2026-12-09).

---
© 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI · Personal views from a private learning lab, not my employer's.
