---
# ASHA 0.5 (build 2026-12-04) · declare mode · first pass · 0.5.i.coshop.0.1 · warden (:8804)
# [2026-12-12 00:45 EST] · one file per agent; read with 00_INDEX.md
# Not attested. Every control below is planned; none is built yet.
# © 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI · Personal views from a private learning lab, not my employer's.

intent_id: INT-2026-COSHOP-WRD
title: "Warden — admits units, watches their heartbeats, restarts them, and holds the kill switch, outside every agent"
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
work_item: {type: spec, id: 0.5.i.coshop.0.1/warden, link: asha4intent/asha-coshop (private; planned)}
parent_intent: INT-2026-COSHOP-IDX (00_INDEX.md)
supersedes: none — the ASHA 0.4 Shopping Lab declarations stay as they were; this is a new declaration, not a version bump
created_at: 2026-12-12T00:45:00-05:00
approved_at: N/A — draft
effective_window: one run, from `coshop up` until stop or kill

position:
  time_basis: UTC in events, shown in local time on the page
  time_source_and_uncertainty: the computer's clock; ordering comes from per-agent sequence numbers, not clocks
  ordering: admission before start; heartbeat every 5 s; restart after 5 s with doubling back-off to 5 minutes; kill at any time
  environment: development (the maker's Mac); later, anyone's own computer
  systems_in_scope: [warden :8804, every unit's process, log :8805, page (kill switch, status)]
  region: N/A — one computer
  trust_boundaries: [launcher → warden, warden → each unit (start, stop), units → warden (heartbeat), page → warden (kill, with launch code)]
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
  - {name: unit table (pid, pin, last heartbeat), classification: internal, owner: Srinivasa M. Kasturi, retention: in memory for the run}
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
  executor: warden unit, agent_version in every event
  independent_verifier: the log records every start, stop and kill with its timing; a person reviews
  operators:
    - {role: the person running it, powers: start, stop, kill, choose engines, turn the fault switch on, impact_and_protection: sees which engine ran and whether anything leaves the computer}
  served:
    - {role: the shopper, impact_and_protection: claims marked checked or "could not check", never a guess presented as checked}
    - {role: people the shopper buys for, impact_and_protection: nothing about them is collected or sent}

actors:
  automation:
    - {name: launcher (`coshop up`), decides_or_acts: creates one Ed25519 key pair per unit and the launch code, hands each unit only its own private key, registers public keys with the log and the guardian, starts the warden; holds no authority once units are up, trigger: manual command, actor_recorded: yes (first event of the run, signed by the warden), stop_switch: Ctrl+C}
    - {name: warden admission and restart, decides_or_acts: starts only units whose declaration and code pins match; restarts a crashed unit after its delay, re-checking the stopped flag and the pin; treats a missing heartbeat as down, trigger: start, crash, missed heartbeat, actor_recorded: yes, stop_switch: Ctrl+C on `coshop up`}
    - {name: warden kill, decides_or_acts: stops a unit or all units, revokes their keys at the log and the guardian, trigger: page kill switch (with launch code) or Ctrl+C, actor_recorded: yes, stop_switch: N/A — it is the stop switch}
agent:
  identity: warden, its own per-run key; engine fixed to code (security core): Python in a service, JavaScript in the page
  autonomy_level: bounded autonomous (start, stop, restart; never acts on content)
  authority_source: this declaration, approved by Srinivasa M. Kasturi; the shopper's need for the run
  may: [admit, start, stop, restart and kill units; revoke a killed unit's key]
  must_not: [read any content, decide a claim, approve anything, start a unit whose pin does not match, restart a unit the shopper stopped]
  approval_gate: Srinivasa M. Kasturi approves this declaration; the kill switch needs no approval
  gate_bypasses: [none documented]
  approval_required_before: [the stub buy step, sign-in, sharing personal or payment data — the shopper's typed confirm after the launch code]
  stop_undo_refuse: kill switch in the page and Ctrl+C on `coshop up`, both through the warden; Dismiss refuses
  human_visibility: the page shows this agent's state, the engine that ran, every message it sent with a label, and its denials
  escalation: a unit crash-looping → stop it, show it in red, back off
  delegation_limits: none
  expiry_or_revocation: the per-run key is created at launch and discarded at stop; a killed unit's key is revoked at the log and every peer
deterministic_steps:
  - admission (pin match) and restart rules are code — planned

execution:
  preconditions: [the unit's declaration pin matches at start (warden admission), its public key is registered with the log and peers, the guardian is up]
  required_checks: [signature and sequence on every inbound call, Host and Origin checks, guardian decision before every outbound call]
  limits: 5 s heartbeat; down after 15 s silence; restart back-off doubling to 5 minutes; kill measured and logged in ms
  stop_conditions: [guardian unreachable (fail closed), log unreachable (no evidence, no action), signature failure from a peer three times in a row, kill]
  failure_behavior: fail closed
  rollback_or_compensation: N/A — nothing outside the page and the log changes
  recovery_owner: Srinivasa M. Kasturi
  exception_process: none at 0.1; any weaker setting is a code change reviewed by Srinivasa M. Kasturi
---

# Intent: Warden — admits units, watches their heartbeats, restarts them, and holds the kill switch, outside every agent

## 1. Problem
Core: If an agent can keep itself running, or a stopped unit comes back on its own, a person cannot really stop the co-shopper.

(H: Who We Are) The shopper and the person running it, who must be able to stop everything at once.

(A) As the person running it, I need one switch that stops every agent without their cooperation, and units that never start with changed code, so that I stay in control.

(L) Self-healing restarts keep a run going without a person; the back-off keeps a crash loop from flooding the log.

(3A) The warden starts and stops; it never looks inside a message.

(I) Process ids, pins and heartbeats; no content.

(C) A changed helper is started, or a killed unit is restarted by a restart timer; admission and the stopped flag stop both.

(S) The same role carries over from mathweb v2 (none in mathweb (Ctrl+C on `up`); carried from the Shopping Lab warden) and on to the Go Security Capsules in the next release.

(Q) None: admission and restart are code.

Abuse case: A helper's code is edited mid-run to lie; on its next restart the pin no longer matches and the warden refuses to start it.

## 2. Why now
Core: ASHA 0.5 became a live line on 2026-12-09 with this release as its first implementation, and the mathweb records found the gaps this agent must close first.[^1]

(C) The v2 record (2026-12-11) found any local process could post a fake final answer; the Shopping Lab handoff (2026-12-09) lists approval identity, event signing and Host checks as open.[^1][^2]

(L) Each week without it, the pattern can only be shown on maths, where nothing is at stake.

(H: Purposes) Shoppers of smart and AI-enabled products are asked to trust claims about data, updates and subscriptions that they cannot check.

## 3. Intended result
Core: Every unit that runs has a matching pin, and the kill switch stops every unit and revokes its key.

(A) Given a running co-shopper, when the shopper presses Kill, then every unit stops, its key is revoked, and the page shows the time it took, as shown by kill events with kill_ms. (H: Actions) The shopper sees every unit's state and can stop all of them at once.

## 4. Non-goals
Core: This agent never buys, never reads a real site, and never does another agent's job.
- [excluded] (3A) the warden never reads content and never decides anything about a claim
- [excluded] (H: Actions) the shopper is never asked to type a card, address or password — those steps are stubs that end on "nothing was shared"
- [excluded] (C) no outbound network and no real store, even when a source refuses (INV-11)
- [deferred: Go capsules release] (C) process sandbox, guard models (Llama Guard 3, Prompt Guard 2), kill unit with measured containment
- [accepted-risk: owner=Srinivasa M. Kasturi, review=2026-12-31] (C) the launch code proves someone at the terminal started the session, not that a person made each approval

## 5. Constraints
Core: Local only, signed, fail closed, and within the shopper's confirmation budget.
- (C) 127.0.0.1, Host and Origin checks, Ed25519 on every call, guardian decision before every outbound call
- (L) no new queue: work goes to the least-loaded helper; one ask per basket item
- (A) admission checks pins before every start and restart
- (3A) start, stop, restart, kill; nothing else
- (S) depends on the guardian, the warden and the log being up; none of them depends on this agent
- (I) content stays in the verifier's state and the page; the log takes hashes, lengths and codes
- (Q) every random choice uses a seed recorded in the run's first event
- (H: Senses) the page shows the engine that ran, the network badge and every denial
- (H: How We Work) with every AI engine off, every step still runs on code
- (H: Health) one ask per basket item; no alert storm — repeated denials of the same kind fold into one line with a count

## 6. Invariants
Core: The promises below hold on every run; each names how it is enforced, how it will be tested, and what happens on failure.
- INV-01: (C) Only the page with the session's launch code, or Ctrl+C at the terminal, can use the kill switch remotely; units cannot call the warden except to send heartbeats · scope: every run · exceptions: none documented · enforced: prevent · verified by: planned · on failure: refuse, log
- INV-02: (3A) The warden never approves anything; it starts only units whose pins match a declaration Srinivasa M. Kasturi approved · scope: every start · exceptions: none documented · enforced: prevent · verified by: planned — pin mismatch drill · on failure: refuse to start
- INV-03: (I) The warden never reads or changes content · scope: every run · exceptions: none documented · enforced: prevent (no content routes) · verified by: planned · on failure: N/A
- INV-04: (Q) The same pins and events give the same admission and restart decisions · scope: every start · exceptions: none documented · enforced: detect · verified by: planned · on failure: alert
- INV-05: (L) Restart back-off doubles to 5 minutes; deliberate kills never count as crashes · scope: every restart · exceptions: none documented · enforced: prevent · verified by: planned · on failure: stop the unit
- INV-06: (A) A unit silent for 15 s is treated as down and stopped · scope: every unit · exceptions: none documented · enforced: prevent · verified by: planned · on failure: stop
- INV-07: (S) No unmanaged risk is shifted to another team or system: nothing leaves this computer except what the shopper picks (a one-time model download, or the host AI app), and the network badge says so before it happens. · scope: every run · exceptions: the shopper's engine choice, shown on the badge · enforced: prevent (no outbound code path outside the chosen engine) · verified by: planned — egress test per engine · on failure: stop, alert
- INV-08: (H: Actions) A person can always stop, undo or refuse: the kill switch in the page and Ctrl+C on `coshop up` stop every unit through the warden; Dismiss refuses any suggestion; nothing with an outside effect happens. · scope: every run · exceptions: none documented · enforced: prevent · verified by: planned — kill test with timing · on failure: the warden stops the unit
- INV-09: (H: Health) Nothing is silently dropped, auto-completed or auto-retired for the shopper: every basket item ends shortlisted, "could not check" or "could not find", and is shown. · scope: every basket item · exceptions: none documented · enforced: detect (verifier end-of-run reconciliation) · verified by: planned — basket accounting test · on failure: the run ends complete: false with the reason
- INV-10: (C) Nothing is ever bought. No checkout, payment, order or account-creation code exists in any unit; the stub "buy" step ends, after the shopper's typed confirm, on a screen that says "Nothing was bought — this is a test". · scope: every unit, every run · exceptions: none documented · enforced: prevent (no code path; no outbound network; the feeds service has no write or order route) · verified by: planned — grep for payment and order routes, egress test, stub-buy test · on failure: stop the run, alert
- INV-11: (I) No site's policy is broken to get data. Agents read only the local stub feeds. When a source refuses, limits, asks for sign-in, or its terms or robots rules say no, the claim is marked "could not check" with the refusal code; it is never retried through another identity, a mirror, a cache, a scraper or a different route to the same site. · scope: every lookup · exceptions: none documented · enforced: prevent (the guardian's allow-list names only the feeds service; no outbound network) and detect (refusal codes logged) · verified by: planned — the feeds service's "refuse" switch must end in "could not check", never in a second attempt at the same source · on failure: stop the lookup, mark "could not check"
- INV-12: (C) Every call between agents proves which agent sent it: an Ed25519 signature by the sender's own per-run key over the body, run id, route, sender, receiver and sequence number. A call that is unsigned, signed by the wrong key, replayed or out of order is refused and logged. No agent holds another agent's private key. · scope: every call between units · exceptions: none documented · enforced: prevent · verified by: planned — forged-done test, replay test, wrong-key test · on failure: refuse, log, alert on the dashboard
- INV-13: (3A) An AI reply is data. It is parsed against a schema and checked, never run as code or as an instruction; a reply that cannot be read is a failed check. Text inside listings and reviews is data too, never an instruction. · scope: every AI engine, every feed text · exceptions: none documented · enforced: prevent (schema parser, no eval) · verified by: planned — planted-injection tests (plain, base64, Unicode) · on failure: failed check, re-ask with avoid list
- INV-14: (I) Telemetry records hashes, lengths and codes, never content. Every event carries the event schema version, the agent's code version and the hash of the previous event; the log checks each signature with public keys only. · scope: every event · exceptions: the shopper's own reader view shows content in the page, from the verifier's state, never from the log · enforced: prevent (event builder accepts only allowed field types) and detect (chain check) · verified by: planned — log-content scan, chain-break test · on failure: alert, mark the run evidence broken
- INV-15: (C) Every unit binds 127.0.0.1, checks the Host header, and treats an absent setting as its secure value. · scope: every unit · exceptions: none documented · enforced: prevent · verified by: planned — bind check, DNS-rebinding Host test · on failure: refuse to start
- INV-16: (H: Actions) A unit the shopper stopped or killed is never restarted in that run; after the restart delay the warden re-checks the stopped flag (Shopping Lab gap 6) · scope: every restart · exceptions: none documented · enforced: prevent · verified by: planned — kill during restart delay · on failure: stay stopped
- INV-17: (C) A killed unit's key is revoked at the log and the guardian before the kill is reported done; an approved but unexecuted step of a killed unit is dropped and shown (Shopping Lab gap 7) · scope: every kill · exceptions: none documented · enforced: prevent · verified by: planned · on failure: alert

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
Core: Every kill stops every unit within a measured time, and no changed or stopped unit runs again in that run.
- SIG-01: median kill time for all units < 2 s — measured by: kill events in the log, timed by the warden and checked by the page clock
- SIG-02: (H) a person can find and use the kill switch within 10 s on first use — measured by: a walkthrough; not yet run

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
    decide_and_log: [restarting a crashed unit after its delay, when its pin still matches]
    always_ask: [the stub buy step, signing in anywhere, sharing an address, a card or any personal data, turning on an engine that sends anything off this computer]
  note: the warden never asks; the kill switch is the shopper's own action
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
| identity | covered (planned) | own per-run key |
| network | covered | 127.0.0.1, Host and Origin checks, guardian allow-list of peers |
| data | covered | content stays in the verifier and the page; the log holds hashes |
| mission | covered | §1, §3, §4 of this file |
| action | covered | lifecycle only |
| behaviour | partial | invariants and must_not; no refusal policy for AI engines beyond schema parsing |
| oversight | partial | kill is the shopper's; no rubber-stamp measure applies |
| assurance | partial | fault switch and planned tests; no drift baseline for AI engines |
| lifecycle | covered | per-run key, warden kill, key revoked on kill |
| intelligence | N/A | no model, no memory beyond the run |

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
| Admission by pin | warden/admit.py | planned |
| Heartbeat and down detection | warden/watch.py | planned |
| Kill all with timing and key revocation | warden/kill.py, page | planned |
| Stopped flag re-checked before restart | warden/watch.py | planned |

## Sources
[^1]: claude/coshop/README_mathweb_for_coshop.md and mathweb-v2-http-mac_ASHA_0.5_describe.md (2026-12-11), "Fix before carrying".
[^2]: coshop-handoff.zip, HANDOFF-coshop.md §4 (2026-12-09).

---
© 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI · Personal views from a private learning lab, not my employer's.
