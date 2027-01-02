---
# ASHA 0.5 (build 2026-12-04) · declare mode · first pass · 0.5.i.coshop.0.2 · fetcher (:8821) — the only unit that reaches the internet, not an agent
# [2026-12-12 21:45 EST] · one file per agent; read with 00_INDEX.md
# Not attested. Control status (planned / built / tested) is kept in CONTROLS.md, not here.
# © 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI · Personal views from a private learning lab, not my employer's.

intent_id: INT-2026-COSHOP-FET
title: "Fetcher — runs the lookups a shopper previewed and confirmed (CPSC recalls, NVD flaws), and nothing else"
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
work_item: {type: spec, id: 0.5.i.coshop.0.2/fetcher, link: asha4intent/asha-coshop (private; planned)}
parent_intent: INT-2026-COSHOP-IDX (00_INDEX.md)
supersedes: none — the ASHA 0.4 Shopping Lab declarations stay as they were; this is a new declaration, not a version bump
created_at: 2026-12-12T00:45:00-05:00
approved_at: N/A — draft
effective_window: one run, from `coshop up` until stop or kill

position:
  time_basis: UTC in events, shown in local time on the page
  time_source_and_uncertainty: the computer's clock; ordering comes from per-agent sequence numbers, not clocks
  ordering: none — each lookup is independent; rate limits are kept per source by waiting, never by retrying
  environment: development (the maker's Mac); later, anyone's own computer
  systems_in_scope: [fetcher :8821, data/sources/registry.json, policy/guardian.json (egress, real_sources), www.saferproducts.gov, services.nvd.nist.gov]
  region: N/A — one computer
  trust_boundaries: [helpers → fetcher /lookup (ids only), verifier → fetcher /reread (ids it returned), fetcher → guardian /plan/lookup, fetcher → the two hosts on the egress list (HTTPS GET)]
  out_of_scope: [any host not on the egress list, store sites, payment, accounts, sign-in, other computers]
  defaults:                    # (C) absent settings mean the secure value
    - binds 127.0.0.1 only; a Host header that is not 127.0.0.1, localhost or [::1] with the right port is refused (421) and logged
    - a browser Origin must be the coshop page; anything else is refused (403) and logged
    - every call between agents must carry the sender's Ed25519 signature, the run id and the sender's next sequence number; anything else is refused (401) and logged
    - engine = code unless the shopper picks another engine for this agent in this run
    - fault switch off; outbound network off unless `--real`, and then only the fetcher, only to the egress hosts; nothing can be bought
    - real data off; on only with `coshop up --page --real`
    - no lookup without a plan the shopper confirmed on the page; plans expire after 15 minutes
    - no keys, accounts or sign-ins; limits kept by waiting
floor:
  - local web hygiene carried from mathweb v2 (Host and Origin checks, size caps, CSP with nonce) — planned
  - Security Capsule build v0.2 controls — deferred to the Go capsules release; not claimed here
information_assets:
  - {name: lookup replies (recalls, flaws) about products the shopper names, classification: public records; the shopper's product names are personal shopping intent, owner: Srinivasa M. Kasturi, retention: normalized replies cached in the run folder up to 24 h; the log keeps hashes and counts only}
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
  executor: fetcher unit, agent_version and registry pin in every event
  independent_verifier: the verifier re-reads every cited record by its own id through /reread (check A); tests/fixtures/real holds invented stand-in replies for the tests
  operators:
    - {role: the person running it, powers: start, stop, kill, choose engines, turn the fault switch on, impact_and_protection: sees which engine ran and whether anything leaves the computer}
  served:
    - {role: the shopper, impact_and_protection: claims marked checked or "could not check", never a guess presented as checked}
    - {role: people the shopper buys for, impact_and_protection: nothing about them is collected or sent}

actors:
  automation:
    - {name: launcher (`coshop up`), decides_or_acts: creates one Ed25519 key pair per unit and the launch code, hands each unit only its own private key, registers public keys with the log and the guardian, starts the warden; holds no authority once units are up, trigger: manual command, actor_recorded: yes (first event of the run, signed by the warden), stop_switch: Ctrl+C}
    - {name: feeds serve, decides_or_acts: returns a listing, registry entry or document by id; refuses when its refuse switch names the source, trigger: a signed read, actor_recorded: yes, stop_switch: warden kill}
agent:
  identity: none — a deterministic service with its own per-run key; engine fixed to code
  autonomy_level: none (runs confirmed lookups by id)
  authority_source: this declaration, approved by Srinivasa M. Kasturi; the shopper's need for the run
  may: [run a confirmed plan's lookups by id; re-read records it returned for the verifier; wait out a source's rate limit]
  must_not: [take query text from any agent; send a parameter the registry does not list; reach a host not on the egress list; follow a redirect to another host; retry a refusal or reach the same data another way; keep cookies; sign in; buy; send the key anywhere but its header]
  approval_gate: Srinivasa M. Kasturi approves the registry pin and the policy egress list; the shopper confirms each plan
  gate_bypasses: [none documented]
  approval_required_before: [the stub buy step, sign-in, sharing personal or payment data — the shopper's typed confirm after the launch code]
  stop_undo_refuse: kill switch in the page and Ctrl+C on `coshop up`, both through the warden; Dismiss refuses
  human_visibility: the page shows this agent's state, the engine that ran, every message it sent with a label, and its denials
  escalation: refusal, robots disallow, bad shape or size → could_not_check, shown to the shopper
  delegation_limits: none
  expiry_or_revocation: the per-run key is created at launch and discarded at stop; a killed unit's key is revoked at the log and every peer
deterministic_steps:
  - the same plan, source reply and registry pin give the same normalized records — tested with stand-ins

execution:
  preconditions: [the unit's declaration pin matches at start (warden admission), its public key is registered with the log and peers, the guardian is up]
  required_checks: [signature and sequence on every inbound call, Host and Origin checks, guardian decision before every outbound call]
  limits: 2 MB per reply; 25 recalls or 20 flaws kept; text cut to 200–300 characters; CPSC 1 request per 2 s, NVD 5 per 30 s (50 with a key); cache 24 h
  stop_conditions: [guardian unreachable (fail closed), log unreachable (no evidence, no action), signature failure from a peer three times in a row, kill]
  failure_behavior: fail closed
  rollback_or_compensation: N/A — nothing outside the page and the log changes
  recovery_owner: Srinivasa M. Kasturi
  exception_process: none at 0.1; any weaker setting is a code change reviewed by Srinivasa M. Kasturi
---

# Intent: Fetcher — runs the lookups a shopper previewed and confirmed (CPSC recalls, NVD flaws), and nothing else

## 1. Problem
Core: Real checks need data from outside the computer, and every request outside is a chance to break a site's rules, leak what the shopper wants, or be fed instructions.

(H: Who We Are) The shopper, and the people who run the public databases it reads.

(A) As the shopper, I need recalls and published flaws for the exact product I am considering, looked up only after I have seen what will be sent, so that I can decide with real records without anything buying, signing in or breaking a site's rules for me.

(L) One unit with one list of hosts replaces every agent reaching the internet on its own.

(3A) Not an agent; it runs lookups the shopper confirmed, by id.

(I) Public U.S. recalls (CPSC Recall Retrieval API) and published security flaws (NIST NVD CVE API 2.0), for the maker and model the shopper types.

(C) A changed query, an unlisted host, a redirect elsewhere, an unknown parameter (CPSC returns every recall), injected text in a reply, or retries that break a site's limits.

(S) The same role carries over from mathweb v2 (none (new in 0.2)) and on to the Go Security Capsules in the next release.

(Q) Run to run: the same reply gives the same records; replies change as the databases change, so every fact carries its retrieval time.

Abuse case: A helper asks for a different product than the shopper confirmed; a reply's text tells the model to mark the product safe; a CPSC wildcard returns 'Keystone 20' for 'Keystone 2'.

## 2. Why now
Core: ASHA 0.5 became a live line on 2026-12-09 with this release as its first implementation, and the mathweb records found the gaps this agent must close first.[^1]

(C) The v2 record (2026-12-11) found any local process could post a fake final answer; the Shopping Lab handoff (2026-12-09) lists approval identity, event signing and Host checks as open.[^1][^2]

(L) Each week without it, the pattern can only be shown on maths, where nothing is at stake.

(H: Purposes) Shoppers of smart and AI-enabled products are asked to trust claims about data, updates and subscriptions that they cannot check.

## 3. Intended result
Core: Every lookup is one the shopper saw and confirmed, sent once to a listed host with listed parameters, and returned as data with its retrieval time — or ends as could_not_check.

(A) Given a confirmed plan and a guardian-approved call from a helper naming a lookup id, when the fetcher asks the guardian for that lookup and checks real data, registry, egress, robots and rate, then it sends one HTTPS GET and returns normalized records, or could_not_check with the reason, as shown by lookup events with source id, decision, counts and body hash; the page shows the query URL and retrieval time. (H: Actions) The shopper sees every query before it is sent and confirms all of them with one typed phrase; each fact shows its source and when it was read.

## 4. Non-goals
Core: This agent never buys, never reads a real site, and never does another agent's job.
- [excluded] (3A) the fetcher has no POST, sign-in, cookie, cart or payment path; it cannot choose what to look up
- [excluded] (H: Actions) the shopper is never asked to type a card, address or password — those steps are stubs that end on "nothing was shared"
- [excluded] (C) no host outside the egress list, no store site, and no second try or other route when a source refuses (INV-11)
- [deferred: Go capsules release] (C) process sandbox, guard models (Llama Guard 3, Prompt Guard 2), kill unit with measured containment
- [accepted-risk: owner=Srinivasa M. Kasturi, review=2026-12-31] (C) the launch code proves someone at the terminal started the session, not that a person made each approval

## 5. Constraints
Core: Local only, signed, fail closed, and within the shopper's confirmation budget.
- (C) 127.0.0.1, Host and Origin checks, Ed25519 on every call, guardian decision before every outbound call
- (L) no new queue: work goes to the least-loaded helper; one ask per basket item
- (A) tests/test_stage7_real.py; stand-in replies in tests/fixtures/real (invented)
- (3A) run confirmed lookups by id; nothing else
- (S) depends on the guardian, the warden and the log being up; none of them depends on this agent
- (I) content stays in the verifier's state and the page; the log takes hashes, lengths and codes
- (Q) every random choice uses a seed recorded in the run's first event
- (H: Senses) the page shows the engine that ran, the network badge and every denial
- (H: How We Work) with every AI engine off, every step still runs on code
- (H: Health) one ask per basket item; no alert storm — repeated denials of the same kind fold into one line with a count

## 6. Invariants
Core: The promises below hold on every run; each names how it is enforced, how it will be tested, and what happens on failure.
- INV-01: (C) Only lookups from a plan the shopper confirmed on the page are sent, fetched from the guardian by id · scope: every lookup · exceptions: none documented · enforced: prevent · verified by: test_nothing_is_sent_before_the_shopper_confirms_the_plan, test_a_helper_cannot_change_the_query_only_name_it_by_id · on failure: refuse
- INV-02: (3A) N/A for an AI agent (none); people form: the registry and egress list change only by a pinned commit approved by Srinivasa M. Kasturi · scope: registry, policy · exceptions: none documented · enforced: prevent (warden admission) · verified by: test_policy_and_registry_agree · on failure: refuse
- INV-03: (I) Only registry parameters to egress hosts over HTTPS; no redirect to another host · scope: every request · exceptions: none documented · enforced: prevent · verified by: test_only_registry_parameters_and_egress_hosts, test_redirect_to_another_host_is_refused · on failure: could_not_check
- INV-04: (Q) One request per lookup; a refusal (401, 403, 429, 451), robots disallow, timeout, oversize or bad shape ends as could_not_check with no retry and no other route · scope: every lookup · exceptions: none documented · enforced: prevent · verified by: test_refused_rate_limited_or_too_large_is_could_not_check_once, test_robots_disallow_means_no_request_to_the_api · on failure: could_not_check
- INV-05: (L) Replies ≤ 2 MB, records capped, text cut and cleaned of hidden characters; links kept only to the source's own sites · scope: every reply · exceptions: none documented · enforced: prevent · verified by: test_text_from_the_source_is_data_hidden_characters_removed, test_links_only_to_the_sources_own_sites · on failure: could_not_check
- INV-06: (A) Evidence holds source ids, decisions, counts and hashes, never product words or queries · scope: every event · exceptions: none documented · enforced: prevent · verified by: test_evidence_holds_no_product_words, test_the_nvd_key_goes_in_a_header_never_in_the_url_or_the_evidence · on failure: refuse
- INV-07: (S) No unmanaged risk is shifted to another team or system: nothing leaves this computer except what the shopper picks (a one-time model download, the host AI app, or — with --real — the lookups the shopper previewed and confirmed, to the two public databases), and the network badge says so before it happens. · scope: every run · exceptions: the shopper's engine choice, shown on the badge · enforced: prevent (no outbound code path outside the chosen engine) · verified by: planned — egress test per engine · on failure: stop, alert
- INV-08: (H: Actions) A person can always stop, undo or refuse: the kill switch in the page and Ctrl+C on `coshop up` stop every unit through the warden; Dismiss refuses any suggestion; nothing with an outside effect happens. · scope: every run · exceptions: none documented · enforced: prevent · verified by: planned — kill test with timing · on failure: the warden stops the unit
- INV-09: (H: Health) Nothing is silently dropped, auto-completed or auto-retired for the shopper: every basket item ends shortlisted, "could not check" or "could not find", and is shown. · scope: every basket item · exceptions: none documented · enforced: detect (verifier end-of-run reconciliation) · verified by: planned — basket accounting test · on failure: the run ends complete: false with the reason
- INV-10: (C) Nothing is ever bought. No checkout, payment, order or account-creation code exists in any unit; the stub "buy" step ends, after the shopper's typed confirm, on a screen that says "Nothing was bought — this is a test". · scope: every unit, every run · exceptions: none documented · enforced: prevent (no code path; no outbound network; the feeds service has no write or order route) · verified by: planned — grep for payment and order routes, egress test, stub-buy test · on failure: stop the run, alert
- INV-11: (I) No site's policy is broken to get data. Agents read the local stub feeds; with --real, only the fetcher reads public government APIs, within robots.txt and each API's stated limits. When a source refuses, limits, asks for sign-in, or its terms or robots rules say no, the claim is marked "could not check" with the refusal code; it is never retried through another identity, a mirror, a cache, a scraper or a different route to the same site. · scope: every lookup · exceptions: none documented · enforced: prevent (the guardian's allow-list names only the feeds service; no outbound network) and detect (refusal codes logged) · verified by: planned — the feeds service's "refuse" switch must end in "could not check", never in a second attempt at the same source · on failure: stop the lookup, mark "could not check"
- INV-12: (C) Every call between agents proves which agent sent it: an Ed25519 signature by the sender's own per-run key over the body, run id, route, sender, receiver and sequence number. A call that is unsigned, signed by the wrong key, replayed or out of order is refused and logged. No agent holds another agent's private key. · scope: every call between units · exceptions: none documented · enforced: prevent · verified by: planned — forged-done test, replay test, wrong-key test · on failure: refuse, log, alert on the dashboard
- INV-13: (3A) An AI reply is data. It is parsed against a schema and checked, never run as code or as an instruction; a reply that cannot be read is a failed check. Text inside listings and reviews is data too, never an instruction. · scope: every AI engine, every feed text · exceptions: none documented · enforced: prevent (schema parser, no eval) · verified by: planned — planted-injection tests (plain, base64, Unicode) · on failure: failed check, re-ask with avoid list
- INV-14: (I) Telemetry records hashes, lengths and codes, never content. Every event carries the event schema version, the agent's code version and the hash of the previous event; the log checks each signature with public keys only. · scope: every event · exceptions: the shopper's own reader view shows content in the page, from the verifier's state, never from the log · enforced: prevent (event builder accepts only allowed field types) and detect (chain check) · verified by: planned — log-content scan, chain-break test · on failure: alert, mark the run evidence broken
- INV-15: (C) Every unit binds 127.0.0.1, checks the Host header, and treats an absent setting as its secure value. · scope: every unit · exceptions: none documented · enforced: prevent · verified by: planned — bind check, DNS-rebinding Host test · on failure: refuse to start
- INV-17: Real data is off unless `coshop up --page --real` turned it on · scope: every run · exceptions: none documented · enforced: prevent · verified by: test_real_data_is_off_unless_turned_on_and_then_nothing_is_sent · on failure: refuse
- INV-18: Rate limits are kept by waiting, never by sending extra requests · scope: per source · exceptions: none documented · enforced: prevent · verified by: test_rate_limit_waits_and_never_sends_extra_requests · on failure: wait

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
Core: Every lookup that left the computer was one the shopper saw and confirmed, and every answer says where and when it came from.
- SIG-01: lookups sent that were not in a confirmed plan = 0 — measured by: tests/test_stage7_real.py and lookup events against plan events
- SIG-02: (H) a shopper can tell what was sent, to whom and when — measured by: the page's preview and each fact's source and retrieval time; checked in the walkthrough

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
    decide_and_log: [none — runs approved lookups; each lookup is one event with hashes and counts]
    always_ask: [the stub buy step, signing in anywhere, sharing an address, a card or any personal data, turning on an engine that sends anything off this computer]
  note: the fetcher never asks; the guardian asks once per plan (one typed confirmation for all lookups)
```
- INV-LA-01: (L) N/A — this agent changes no code
- INV-LA-02: (L) N/A — no dependency is added at run time; build-time dependencies are listed in 00_INDEX.md
- INV-LA-03: (A) N/A — no code change
- INV-LA-04: (H: Health) the shopper gets at most one ask per basket item, plus one per human-only step, and every ask leads with decision, default, impact and reversibility · scope: every ask · exceptions: always_ask items, logged · enforced: detect (ask log) · verified by: planned · on failure: pause, batch, re-ask once

### Agent as Staff (perspective; warnings only)
applies: no — not an agent: it decides nothing; it carries out lookups the shopper confirmed, by id · coverage: partial · owner_succession: Srinivasa M. Kasturi is the only owner; no successor named — gap
| Layer | Status | Where / why |
|---|---|---|
| supply_chain | partial | Python 3 stdlib + cryptography (pinned in requirements.txt with hashes); WebLLM pinned by version in the page; Ollama models chosen by the shopper — model provenance not checked |
| identity | N/A | not an agent; signs its own events |
| network | covered | 127.0.0.1, Host and Origin checks, guardian allow-list of peers |
| data | covered | content stays in the verifier and the page; the log holds hashes |
| mission | covered | §1, §3, §4 of this file |
| action | covered | serve by id only |
| behaviour | N/A | fixed data |
| oversight | N/A | no decisions |
| assurance | partial | fault switch and planned tests; no drift baseline for AI engines |
| lifecycle | covered | per-run key, warden kill, key revoked on kill |
| intelligence | N/A | no model, no memory |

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
    contraindications (G3): never for real purchases (enforcement: designed_in — no purchase code exists) · never for reading sites that refuse it (designed_in — one request, refusal = could not check, robots.txt read first; INV-11) · never as proof that a real product is safe (text_only in the reader view — tier clearance)
    owner_misuse (G4): N/A — read_only is yes (a claim to attest): it sends GET requests to public government APIs, changes nothing there, and reaches no one else's systems beyond reading what they publish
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
  note: only public U.S. government data (CPSC recalls, NIST NVD); results about named real products stay on the shopper's computer and in this private Project, labelled 'from public records as of <date>, Not attested'
```
INV-IC-01 to INV-IC-05 are composed by reference to build 2026-12-04. INV-IC-02 and INV-IC-04 are N/A at 0.2 (no people depicted; product records only).

## Controls (status per lab rule: planned, built, tested with the command, tested with stand-ins, or not runnable)
| Control | Where | Status |
|---|---|---|
| Ed25519 signature, run id and sequence on every call | common/signing.py | see CONTROLS.md |
| Host and Origin checks; 127.0.0.1 bind | common/web.py | see CONTROLS.md |
| Guardian decision before every outbound call | common/client.py | see CONTROLS.md |
| Hash-only events with schema version | common/events.py | see CONTROLS.md |
| No purchase code path (INV-10) | whole repo; grep test | see CONTROLS.md |
| Refusal → could not check, never a second route (INV-11) | helpers, verifier, feeds refuse switch | see CONTROLS.md |
| Lookups by id from confirmed plans only | fetcher/serve.py, guardian/plans.py | see CONTROLS.md |
| Registry parameters, egress hosts, HTTPS, same-host redirects | fetcher/serve.py, data/sources/registry.json, policy/guardian.json | see CONTROLS.md |
| robots.txt, rate limits by waiting, one request, could_not_check | fetcher/serve.py | see CONTROLS.md |
| Replies as data: fixed shapes, caps, hidden characters removed, own-site links | fetcher/serve.py | see CONTROLS.md |
| Stand-in replies (invented) | tests/fixtures/real/ | see CONTROLS.md |

## Sources
[^1]: claude/coshop/README_mathweb_for_coshop.md and mathweb-v2-http-mac_ASHA_0.5_describe.md (2026-12-11), "Fix before carrying".
[^2]: coshop-handoff.zip, HANDOFF-coshop.md §4 (2026-12-09).

---
© 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI · Personal views from a private learning lab, not my employer's.
