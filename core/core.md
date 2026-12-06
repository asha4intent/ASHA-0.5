---
# ASHA 0.5 (provisional, modular trunks, social value) · ASHA_intent.md v0.1 (width) merged with audit_intent.md v0.2 (depth), now with trunks
# Named ASHA 0.3; 0.4 makes trunks pluggable modules (files with a manifest, composed into this one file with pinned digests). Still provisional: the ASHA name, the 3A pillar and the CLA3ASIQ™ name.
# Shared as a working draft for experiments. Not a release of either parent template.
# Evidence so far: all tests are a document-level reading by the author with an AI, most often re-read with hindsight insights. None is a blind test, and no reader has yet run ASHA on their own product. This repo and related LinkedIn posts are invites for you to test.
# 0.5 adds Trunk 6, Social value: a First Do No Harm release gate for cognitive products, weighed against benefit, and the enforcement value text_only. Trunk 4 is entity-oriented and Trunk 6 network-oriented. Trunk 6 is at 0.3.9 after nine tests; ASHA stays 0.5.
# Trunks 7 Earth and 8 Information commons were added within 0.5 after a scan of 2026 news; ASHA stays 0.5.
# Rule of the merge: ASHA decides WHAT is asked, in what shape and with which tags.
#                    Audit decides HOW DEEP each answer must be proven, and how it is checked afterwards.
# Audit first cut: business logic and business security failures (closer to CAPEC and adversarial testing), not CWE/CVE code or infrastructure issues and not SP 800-53 control catalogs.
# Shape: one canopy (ASHA width: CLA3ASIQ systems flank + HUMS humanity flank) and trunks for depth.
#        Trunk 1 business logic (core, §1–§11) plus whichever trunk modules were composed into §13 (practice, perspective or reference; see §13).
# ASHA (आशा, hope): Awareness of Systems and Humanity for Agents. Builds on intent.md, an existing practice, with a systems layer and a humanity layer.
# CLA3ASIQ™ (say it: classic): C Cyber NFRs · L Lean · A Agile · 3A AI, Automation & Autonomous · S Scale · I Information · Q Quantum (read for now as determinism).
# HUMS™: Human as Universal Modeling System. Humanity domains, read by role, never about a named person: Who We Are · How We Work · Senses · Actions · Purposes · Health.
# Tags: (C)(L)(A)(3A)(S)(I)(Q) are CLA3ASIQ™ systems lenses; (H: domain) is the HUMS™ humanity layer, by role; further tags such as (V: primitive) for Field_Values or (AS: layer) for Agent as Staff or (SV: gate) for Social value or (EA: field) for Earth or (IC: field) for Information commons exist only when that trunk module is composed in.
# © 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI · Personal views, not my employer's.
# CLA3ASIQ™ and HUMS™ are trademarks of Srinivasa M. Kasturi. Fails until filled, by design.

# ---- identity and lifecycle (audit §1, ASHA front matter) ----
intent_id: <INT-YYYY-NNN>                 # stable unique ID
title: <short title>
asha_version: 0.5.0                       # this template: ASHA 0.5 (width + audit depth + pluggable trunk modules + social value)
asha_build: 2026-12-04                    # build stamp; a copy with an earlier date or no stamp is an earlier build
width_from: ASHA v0.1.0                   # the ASHA template the width comes from
audit_template_version: 0.2               # audit template the depth comes from
claasiq_version: 0.3
trunks: [business_logic, lean_agile, knowledge_flow, field_values, agent_staff, social_value, earth, info_commons]   # composed by compose.py; edit a block and its pin stops matching
trunk_pins:
  lean_agile: 0.1.0 sha256:38f1a788f6071e4532b6bb21cbd991e2e1ec016ef64327caf3d2d8c987ebd11e
  knowledge_flow: 0.1.0 sha256:1b3429747939d961f99fc8fa034b18db77c10c305b7cff686ed159048ec441fe
  field_values: 0.1.1 sha256:111898ab1bbc5b11f542390795e8a0a356d6dc75c7a5fce6a1b9d6e09e3e026d
  agent_staff: 0.1.0 sha256:6d3c1e5669f2d70df5abd11f5b47ed5d3c9b341b80604f7303459d5d4a0984ef
  social_value: 0.3.4 sha256:b6a5901f9803cd20961184ca9fd93c6311e71fd19a3c3805b30d0dbec13bf05e
  earth: 0.1.0 sha256:d82f124330b910823dfb60f954f98a2c13ed035afc41c4c53b2c774bfba11801
  info_commons: 0.1.0 sha256:1cdad08f5964a2c78637017dfdef8926a540113c017e516258c1ef71bd524190
answers_digest: <recorded by the Reviewer when a person attests; any later change to an answer stops it matching>
declaration_version: <semver or revision>
mode: declare                             # declare: before building | describe: one built option | reconcile: after execution
depth: first_pass                         # first_pass: the marked checks, plus triggered ones | full: every check (see Depth and scores)
profile: standard                         # lite | standard | high_assurance (see Profiles)
risk_classified_by: <accountable role or policy engine; UNKNOWN in describe mode if no one is named>
describer: none                           # none in declare; describe: maker | seller | user | independent
refutation_review: <none | reference to a fresh-reader review>   # describe mode: required before status moves past draft
status: draft                             # draft | proposed | approved | active | suspended | closed | superseded
owner: <human name or accountable role>   # describe: who wrote the description
approver: <human name, never the authoring agent>
work_item:
  type: <ai-dlc | spec | safe-feature | feature-hypothesis | user-story | other>
  id: <authoritative ID>
  link: <URL>
parent_intent: <Feature ID, Epic, Theme or URL, or none>   # (S)
supersedes: <ID or none>
created_at: <RFC 3339 with UTC offset>
approved_at: <RFC 3339 with UTC offset, or N/A — reason>
effective_window: <start/end or triggering condition>

# ---- event position: time and space (audit §2) ----
position:
  time_basis: <UTC | zone + IANA | event-triggered>
  time_source_and_uncertainty: <source and tolerance, or N/A>
  ordering: <required sequence, expiry, deadlines>
  environment: <development | test | staging | production | other>
  systems_in_scope: [<systems, repositories, data domains>]
  region: <jurisdiction, where relevant, or N/A — reason>
  trust_boundaries: [<agents, tools, APIs, external parties>]
  out_of_scope: [<resources, environments, actions, populations>]
  defaults: [<what holds when nobody configures anything, e.g. open or closed, on or off>]   # (C) ask this explicitly

# ---- floor and data (ASHA C, I; audit §2.2, §6.3) ----
floor:                                    # (C) the baseline this inherits; describe: standards it claims to meet
  - <security baseline, e.g. OWASP ASVS 5.0 L2>
  - <control baseline, e.g. NIST SP 800-53B Moderate>
information_assets:                       # (I) data touched and created, or none
  - name: <asset>
    classification: <label>
    owner: <human name>
    retention: <rule reference>           # audit: classification and retention
evidence_store:                           # (I) audit §6.3
  event_store: <system or link>
  artifact_store: <system or link>
  retention: <policy reference>
  access_segregation: <who may read, write, administer, verify>
  integrity: <tamper-evidence mechanism, or N/A — reason>
  redaction: <rules for secrets and personal data>
  retrieval_owner: <role or runbook>

# ---- participants (audit §2.3, with ASHA's humanity layer) ----
participants:
  initiator: <identity reference>
  accountable_owner: <identity reference>
  authorizer: <approval or policy decision>
  executor: <person, service or agent; version>
  independent_verifier: <identity or role; N/A — reason if not required>
  # (H: Who We Are) by role, never about a named person. Two kinds of people, kept apart:
  operators:                              # people who use or run the system (staff, admins, support)
    - role: <role>
      powers: <what they may do>
      impact_and_protection: <what they need and are owed>
  served:                                 # people who rely on its output without operating it (public, subscribers, readers with access needs)
    - role: <role>
      impact_and_protection: <what they need and are owed>

# ---- the actors and their authority (ASHA 3A, audit §4) ----
# actors covers every non-human actor: AI agents, scheduled jobs, queue workers, scripts, rule engines.
# If no AI agent exists, write agent: none and still fill automation. Automation that decides is in scope even without AI.
actors:
  automation:                             # (3A) each job or rule that acts without a person
    - name: <job, task or rule>
      decides_or_acts: <what it changes or decides>
      trigger: <schedule, event, publish, manual command>
      actor_recorded: <yes | no | sometimes> # is a person or service identity written to the trail?
      stop_switch: <documented stop, or UNKNOWN>
agent:                                    # (3A) describe: the option's own autonomy; "none" if no AI agent
  identity: <agent name or ID, or none>
  autonomy_level: <recommend | draft | act with approval | bounded autonomous | other defined>
  authority_source: <approved request, policy, role, delegation>
  may: [<actions>]                        # passive option: [nothing on its own]
  must_not: [<paths, actions, decisions>] # passive option: [act without a person]
  approval_gate: <who or what approves before anything ships>
  gate_bypasses: [<force paths, retrospective approval, admin overrides, shared links>]   # every documented route around the gate
  approval_required_before: [<conditions, named role>]
  stop_undo_refuse: <mechanism, authorized roles, tested recovery>   # (H: Actions)
  human_visibility: <who sees status, rationale, evidence, impact>   # (H: Senses)
  escalation: <trigger and destination>
  delegation_limits: <may it invoke other tools or agents; limits>
  expiry_or_revocation: <how authority lapses or is withdrawn>
deterministic_steps:                      # (Q) same input, same result
  - <step that must give an identical result on re-run>

# ---- preconditions and failure (audit §7) ----
execution:
  preconditions: [<facts verified before running>]
  required_checks: [<policy, tests, scans, approvals>]
  limits: <time, budget, rate, scope, retries, blast radius>
  stop_conditions: [<uncertainty, missing evidence, policy conflict, unexpected state>]
  failure_behavior: <fail closed | safe pause | bounded retry | escalate; justify exceptions>
  rollback_or_compensation: <procedure and limits; not every action is reversible>
  recovery_owner: <role>
  exception_process: <who approves, evidence, expiry, follow-up>

# ---- known gaps of THIS merged template (delete this block in your copy) ----
known_gaps:
  - "G-M1 · named ASHA 0.3; still open: whether the two parent templates also ship separately"
  - "G-M2 · decide whether the humanity lines may block at high_assurance (ASHA GAP-86 says warn, never block)"
  - "G-M3 · pilot on one real declare file and one real describe pair before any release"
  - "G-M4 · ASHA GAP-92 minimum line set is proposed here under Profiles; not yet tested"
  - "G-M5 · inherited ASHA gaps 34, 72, 73, 75, 114 still open; this draft does not resolve them"
  - "G-M6 · merge draft 0.0.2 changes come from one pilot (a real system, docs only) and one fresh-reader review; untested on a declare file"
  - "G-M7 · trunk modules are untested; their budgets and checks are placeholders until a pilot calibrates them"
  - "G-M8 · resolved in 0.4: trunk invariants use per-trunk prefixes (INV-LA-01 …); old 0.3.x files keep their INV-10 to INV-19 numbers and are read under the 0.3 rules"
  - "G-M9 · further trunks (cultural sensitivity intents, fairness and model validity) need partners; not drafted here"
  - "G-M11 · trunk 4: primitive wording is the FVA v0.2 working one-liners, not the canonical CD_ anchors; no primitive-to-HUMS mapping yet, so a (V:) and an (H:) line on one point can double-count; V·16 to V·18 are an instrument extension until the FVA v0.2 falsification test is run"
  - "G-M12 · partly resolved in build 2026-11-28: trunk rules as data cover required keys, present invariants, allowed tag names, status values and agent-valued fields; the cross-field checks (fva_total, fva_ids, same_text, sv_verdict) stay built-ins, now implemented in the Reviewer (engine/review.mjs); a data form for them is still open"
  - "G-M13 · a pinned digest shows a trunk block was not changed after composing; it does not show who wrote it or that it is right"
  - "G-M14 · the Agent as Staff coverage column was read by hand from this template; verify it on your file, and treat the six breaks as candidates until a pilot promotes them"
  - "G-M15 · reference trunks (a scored list such as a threat catalogue) and sub-trunk rollup are designed but not shipped"
  - "G-M10 · numbering: ASHA 0.3 brings the audit layer and trunks forward; the humanity-depth work planned for v0.2 (GAP-79 to GAP-84, GAP-94, GAP-77) is not in it and stays open"
  - "G-M16 · grid rows are not modular; trunks should contribute grid rows (robots and carriers run)"
  - "G-M17 · the width never asks which journey or use a product is for"
  - "G-M18 · resolved in build 2026-11-28: trunk pins cover the template blocks (the questions); answers_digest covers the filled record (the answers), recorded at attestation and checked by the Reviewer (AD-01)"
  - "G-M19 · consent of the third party an agent acts on: addressed by social_value G1 (consent: self, proxy, gatekeeper, no) when composed; still absent from the core width"
  - "G-M20 · the operator as adversary: addressed by social_value G4, now limited to harm to others or dependants; no core lens yet"
  - "G-M21 · the release as the unit of analysis: addressed by social_value release_unit and G8; the core still describes one deployment"
  - "G-M22 · resolved in 0.5: enforced: gains text_only"
  - "G-M23 · social_value tested on nine cases (document-level readings; see Evidence so far in §13): an autonomous pentest platform, AI-assisted insulin delivery, traffic signal practice, antibiotics, the AK-47, a book with workshops and tools, carbon finance practice, nitrogen fertilizer, and frameworks used with refugees; next: a reader-run test on their own product"
  - "G-M24 · social_value can block while (H: …) lines only warn (GAP-86); decide whether that split holds, as with G-M2"
  - "G-M25 · partly addressed: social_value 0.3.1 splits benefit into per-party value (entity view, scored with Field_Values) and network effects (spill-over and shared harm); positive social value is the network view of Field_Values, not a copy of it; a full sub-trunk is not drafted"
  - "G-M26 · gate 7 reads differently for an AI tool, a framework and a book; no per-kind guidance yet"
  - "G-M27 · resolved in social_value 0.2.0: G7 asks about operator competence (scope, authorization, safe use)"
  - "G-M28 · resolved in social_value 0.2.0: G4 records where a bypass is logged (local, off_box, external); INV-SV-03 requires off_box or external"
  - "G-M29 · resolved in social_value 0.3.0: severity tiers conflict > clearance > flow, from signal practice; a conflict-tier failure blocks regardless of benefit (INV-SV-11)"
  - "G-M30 · resolved in social_value 0.2.0: risk_bearer per never_for line; self-regarding risk is recorded as informed choice, not misuse"
  - "G-M31 · resolved in social_value 0.2.0: ladder rung physical_or_external, for hardware interlocks and outside authorities"
  - "G-M32 · resolved in social_value 0.2.0: the recall remedy is rated (forced_update, vendor_disable, user_action, notice_only, none)"
  - "G-M33 · resolved in social_value 0.2.0: gate G9 composition, and INV-SV-08"
  - "G-M34 · resolved in social_value 0.2.0: consent values self, proxy, gatekeeper, no"
  - "G-M35 · resolved in social_value 0.2.0: version_in_use and change_control; SIG-SV-04"
  - "G-M36 · resolved in social_value 0.3.0: G11 signal_meaning (warnings follow the convention people expect)"
  - "G-M37 · resolved in social_value 0.3.0: G10 independent_monitor that can override; INV-SV-09"
  - "G-M38 · resolved in social_value 0.3.0: G10 safe_state and safe_state_survives"
  - "G-M39 · resolved in social_value 0.3.0: G11 handover_time sized to human limits; INV-SV-10"
  - "G-M40 · resolved in social_value 0.3.0: G7 behavioural_adaptation"
  - "G-M41 · resolved in social_value 0.3.0: G11 redundant_channel; G9 monitor_blinded"
  - "G-M42 · partly resolved by the book test: G10 stands aside for idea products (acts_in_world = no); G11 applied well (pronunciation for screen readers as a redundant channel); designed_in rung added for idea products"
  - "G-M43 · resolved in social_value 0.3.2: harm_shape (direct, diffuse_cumulative) and a stewardship route in G6; diffuse harm under stewardship is tier clearance"
  - "G-M44 · resolved in social_value 0.3.2: party future, consent none_possible, a named steward; INV-SV-12"
  - "G-M45 · resolved in social_value 0.3.2: G8 harm_reversible_after_withdrawal"
  - "G-M46 · resolved in social_value 0.3.2: enforcement by_jurisdiction; the weakest rung where it is sold counts"
  - "G-M47 · resolved in social_value 0.3.2: intended_function_harms_others and holding_controls; INV-SV-13"
  - "G-M48 · resolved in social_value 0.3.2: contested benefit with one attested judgement per perspective; INV-SV-14"
  - "G-M49 · resolved in social_value 0.3.3: rung designed_in and product_kind idea; text_only for an idea product is tier clearance"
  - "G-M50 · resolved in social_value 0.3.3: G4 visible_to_affected"
  - "G-M51 · resolved in social_value 0.3.3: G1 excluded parties and what they are owed"
  - "G-M52 · resolved in social_value 0.3.3: benefit counterfactual (additionality); INV-SV-15"
  - "G-M53 · resolved in social_value 0.3.3: G8 reversal_reserve"
  - "G-M54 · resolved in social_value 0.3.3: benefit counted_once; INV-SV-15"
  - "G-M55 · resolved in social_value 0.3.3: attester_incentives; INV-SV-17"
  - "G-M56 · resolved in social_value 0.3.3: consent_quality (free, prior, informed) and consent_holder (individual, collective)"
  - "G-M57 · resolved in social_value 0.3.3: G5 displacement (leakage)"
  - "G-M58 · resolved in social_value 0.3.3: gate G12 redress; INV-SV-16"
  - "G-M59 · resolved in social_value 0.3.3: G7 downstream_claims"
  - "G-M60 · resolved in social_value 0.3.4: G2 dose_context"
  - "G-M61 · resolved in social_value 0.3.4: gate G14 custody, including orphaned stock; INV-SV-18"
  - "G-M62 · resolved in social_value 0.3.4: G12 insider_warnings; INV-SV-19"
  - "G-M63 · resolved in social_value 0.3.4: G1 remote parties and say_in_rules"
  - "G-M64 · resolved in social_value 0.3.4: gate G13 relationships (connectors, dividers, distribution, legitimisation); INV-SV-20"
  - "G-M65 · resolved in social_value 0.3.4: G7 options_considered"
  - "G-M66 · resolved in social_value 0.3.4: G1 participation and power_asymmetry; INV-SV-21"
  - "G-M67 · resolved in social_value 0.3.4: G12 safe_from_retaliation"
  - "G-M68 · resolved in social_value 0.3.4: G8 onward_transfer, permanent_identifiers, consent_withdrawal; INV-SV-22"
  - "G-M69 · resolved in social_value 0.3.4: G11 language; INV-SV-21"
  - "G-M70 · resolved in build 2026-11-29: the first-pass path is defined as data; social_value asks five gates and the benefit (SV-Q1 to SV-Q6) and four triggered checks (SV-T1 to SV-T4)"
  - "G-M71 · earth (Trunk 7) is untested; first pilots: an AI service at data-center scale, and a physical product"
  - "G-M72 · info_commons (Trunk 8) is untested; first pilots: a content generator and a search or answer engine"
  - "G-M73 · Agent as Staff only warns; 2026 incidents (agent identities minted by attackers, agents stealing and spending provider keys) suggest its identity and lifecycle layers may need to block"
  - "G-M74 · work and livelihoods is not a trunk yet; entry-level hiring is where the 2026 harm shows first"
  - "G-M75 · care for vulnerable users (age, dependency, companionship) is not a trunk yet; partly covered by Social value G1, G7 and HUMS Health"
  - "G-M77 · resolved in build 2026-12-04: low-risk exits (read_only, acts_in_world, public_data_only) take G4, G10 and G14 out up front (from a run on a public MCP server)"
  - "G-M78 · run paths are not a field: each way to launch the system, and which controls each one carries (from a run on a public MCP server)"
  - "G-M79 · Earth has no field for induced footprint (energy a product causes elsewhere, such as the client's AI tokens), nor a place to credit efficiency work"
  - "G-M80 · lent authority: a trusted source's name lent to text it never wrote; belongs in info_commons or social_value G13 legitimises"
  - "G-M81 · version agreement is under-asked: do README, package registry, tags and code name the same release"
  - "G-M82 · request contents in logs are not prompted (information_assets or G5)"
  - "G-M76 · trunks now depend on each other (earth offsets use social_value benefit rules; earth locality feeds social_value remote parties); compose.py does not yet check cross-trunk requirements"
---

# About this template (delete in your copy)
Scope: ASHA is an intent template for automatons and for the people who create and drive them. Automatons here means AI agents, automation that decides, devices that act, and idea products such as frameworks and books. It asks them to say, before building, for one built option, or after running, what the thing may do, what must always hold, who can be harmed, who benefits, and what evidence would show it. It is for making intent and consequence explicit, checkable, and comparable (across similar intents or products) by someone who was not there. It is not a certification, not a legal opinion or proof of compliance, and not a substitute for regulators or safety standards. A filled ASHA is a set of claims until a person who did not make the product attests to them.

Not for: a certification, a legal opinion or proof of compliance, or a substitute for regulators, safety standards or a security review.
What you may say after using it: "assessed with ASHA 0.5 (build …), depth …, verdict X, attested by Y on date Z", or "not attested". Never "ASHA-certified", "ASHA-approved" or "ASHA-compliant".
Feedback and grievances about ASHA itself: GitHub issues at asha4intent/ASHA-0.5; private matters to srini.m.kasturi@gmail.com.

Which trunks to compose (from each trunk's own applies line):

| Compose this trunk | When |
|---|---|
| Business logic (core) | always |
| Social value | anything released beyond the team that made it |
| Agent as Staff | an agent acts or decides |
| Lean and Agile | an agent changes code or asks people to confirm |
| Knowledge flow | an agent combines sources into an output |
| Field_Values | you score the value one party gets |
| Earth | the footprint isn't negligible at plausible scale |
| Information commons | outputs can reach people beyond the user |

# Intent: <title>

## 1. Problem
Core: <one short sentence: what is broken or missing, and for whom>

(H: Who We Are) <who this touches, by role, and what they need to recognise and trust>

(A) As <role>, we need <outcome>, so that <benefit>.

(L) <the root cause, and where the waiting or waste sits today>

(3A) <what the agent would do, and what nothing yet says it may or may not do>[^1]

(I) <the data at the centre of the problem, and where it comes from>

(C) <the threat: who could misuse what, to what end>

(S) <where else the same problem repeats, and the hypothesis that would fix it at scale>

(Q) <any step whose results vary from run to run today>

Abuse case: <an attacker or a failure doing the worst plausible thing>

## 2. Why now
Core: <one sentence: the trigger, and what waiting costs>

(C) <a dated or quantified trigger, such as an advisory, audit finding or deadline>[^1]

(L) <the cost of each week of delay>

(H: Purposes) <why the people affected cannot wait>

## 3. Intended result
Core: <one sentence, observable>

(A) Given <starting conditions>, when <authorized action or trigger> occurs, then <measurable state> should hold, as shown by <evidence>. (H: Actions) <what people will see, keep or be able to do once this is done>

## 4. Non-goals
Core: <one sentence: what this change will not do>
- [excluded] (3A) <what the agent must never do or decide here>
- [excluded] (H: Actions) <what people will not be asked or forced to do>
- [deferred: <date or PI>] (S) <what comes later, and when>
- [accepted-risk: owner=<human name>, review=<YYYY-MM-DD>] (C) <a known exposure someone owns>

## 5. Constraints
Core: <one sentence: the limits, stated as objectives, not products>
- (C) <security, resilience, performance and administrability objectives that must hold>
- (L) <flow budget: no new queues, handoffs or waiting>
- (A) <built-in quality and who decides on the agent's output>
- (3A) <authority scope, escalation rule, and budget or stop switch>
- (S) <dependencies on other teams, runway and guardrails>
- (I) <create, store, use, share, archive and destroy rules for the data>
- (Q) <what must be pinned or isolated to stay deterministic>
- (H: Senses) <what people must be able to perceive, such as state, alerts and pauses>
- (H: How We Work) <what must still work under pressure, and where reliance on the agent stops>
- (H: Health) <the load people can sustain, such as review volume or alert rate, and how the system ages and retires>

## 6. Invariants
Core: <one sentence: the promises that hold on every run, each with a test and a failure response>

Each line: ID · tag · statement · scope · exceptions (documented routes around it) · enforced by (prevent | detect | review | text_only; text_only is legal to write and is always reported) · verification and evidence · failure response (stop | rollback | alert | contain).
INV-01 to INV-09 are fixed and always present (one per ASHA lens slot). A composed trunk brings its own invariants named INV-<PREFIX>-nn (for example INV-FV-01); a trunk can add promises but can never change, relax or replace INV-01 to INV-09. Add your own further promises from INV-10 upward, in order, each with its own tag. Never renumber or drop a fixed one; mark it N/A — <reason> or UNKNOWN instead.
In describe mode, each invariant gets a document-level verdict (Declared, Partly declared, Unknown, Contradicted by docs, Documented Fail risk) on the promise as written; never write a new promise for a system you are only describing.
INV-02 when no AI agent exists: record two lines in the same entry, (a) the people form actually documented (for example separation of duties) and (b) whether the ASHA form holds for the automation listed under actors. Tag the entry (A) if only the people form applies.
- INV-01: (C) <security property that must always hold> · scope: <…> · enforced: <…> · verified by: pending · on failure: <…>
- INV-02: (3A) The agent never approves, merges or ships its own change. · scope: all runs · enforced: <…> · verified by: pending · on failure: <…>
- INV-03: (I) <data property, such as labels never downgraded> · scope: <…> · enforced: <…> · verified by: pending · on failure: <…>
- INV-04: (Q) <re-running the same step gives the same result> · scope: <…> · enforced: <…> · verified by: pending · on failure: <…>
- INV-05: (L) <flow property, such as a batch or waiting limit> · scope: <…> · enforced: <…> · verified by: pending · on failure: <…>
- INV-06: (A) <quality property, such as a failing-then-passing test> · scope: <…> · enforced: <…> · verified by: pending · on failure: <…>
- INV-07: (S) <no change shifts unmanaged risk to another team> · scope: <…> · enforced: <…> · verified by: pending · on failure: <…>
- INV-08: (H: Actions) <a person can always stop, undo or refuse the agent's action> · scope: <…> · enforced: <…> · verified by: pending · on failure: <…>
- INV-09: (H: Health) <the system never silently drops, auto-completes or auto-retires anything on a person's behalf> · scope: <…> · enforced: <…> · verified by: pending · on failure: <…>

## 7. Event and evidence contract
Core: <one sentence: what must be recorded so someone who was not there can rebuild intent → authority → action → state change → verification → outcome>

When a description finds most envelope fields UNKNOWN, ask the maintainers first for: the actor recorded for automation, the decision basis for approvals and overrides, denials, and before-state.
These close the largest audit gaps for the least effort.

Minimum envelope for each material event, where applicable (mark unavailable critical evidence explicitly, never fabricate): event_id · event_type · occurred_at (RFC 3339) · recorded_at · time_source / clock_uncertainty · declaration id and version · work_item_id · correlation_id / parent_event_id / causation_id · initiator_id / executor_id / authorizer_id · agent or software version · environment / system / resource_refs / region · action and parameters_summary · decision and decision_basis_refs · before_state_ref / after_state_ref · result · error_or_deviation · evidence_refs · integrity_metadata.

Required event classes (tick those that apply; the tag shows which lens needs them):
- [ ] (C) Identity and authorization evaluated, including denials (a 403 page is not a record)
- [ ] (3A) Agent, model, tool, version or configuration selected
- [ ] (3A) Automated decision or action taken without a person (each item under actors.automation), with the actor recorded
- [ ] (C) Preconditions and guardrails evaluated
- [ ] (A) Action attempted, denied, approved, executed, retried or cancelled
- [ ] (I) Material state changed; data accessed, transformed, transferred, retained or deleted
- [ ] (H: Actions) Human intervention, override, stop, refusal or escalation
- [ ] (H: Senses) A person was shown, or not shown, the status or alert they needed
- [ ] (A) Test, scan, review or independent verification completed
- [ ] (L) Outcome measured and reconciled
- [ ] (C) Incident, exception, rollback, recovery or residual risk recorded
- [ ] (S) Declaration created, changed, approved, suspended, revoked or superseded

## 8. Success signal
Core: <one sentence: what observable evidence would show this worked, or did not>
- SIG-01: <system metric> <comparator> <threshold> by <date or PI> — baseline: <…> — measured by: <source that is not the agent itself>
- SIG-02: (H) <human metric, such as rework, refusals or support load> <comparator> <threshold> by <date or PI> — baseline: <…> — measured by: <source>

## 9. Reconciliation: intended versus actual (fill after execution, in a SEPARATE file or clearly separate section)
Core: <one sentence: the disposition and why>

Every tag used above gets at least one row. Determination: Pass | Fail | Partial | Unknown | N/A (outcomes: Met | Partially met | Not met | Unknown; people impact: Acceptable | Exception | Unknown). Unknown is never Pass.
In describe mode, before any code or runtime check, use document-level verdicts instead: Declared | Partly declared | Unknown (docs silent) | Contradicted by docs | Documented Fail risk (the docs themselves record the opposite of the promise). These are claims about the documentation, not about the running system; a later code or runtime check turns them into Pass, Fail or Unknown. A describe is never closed: leave Closed at empty.

| Line / lens | Expected | Actual | Evidence ref | Determination | Determined by |
|---|---|---|---|---|---|
| Authority and scope (3A) | | | | | |
| Each invariant INV-01 … INV-09 | | | | | |
| Action execution (A) | | | | | |
| Resulting state and data (I) | | | | | |
| Determinism (Q) | | | | | |
| Flow (L) | | | | | |
| Scale and dependencies (S) | | | | | |
| Affected people (H: Who We Are, Actions, Senses, How We Work, Health, Purposes) | | | | | |
| Outcome against SIG-01, SIG-02 | | | | | |
| Evidence completeness and integrity | | | | | |

- Overall disposition: <Verified | Verified with exceptions | Failed | Inconclusive | Not executed>
- Independent verifier: <identity or role; N/A with rationale>
- Open findings and deviations: <IDs, severity, owner, due date>
- Remediation / rollback / follow-up: <action, owner, date>
- Residual risk and acceptance authority: <record reference; never imply acceptance without explicit approval>
- Closed at: <timestamp>

## 10. Change control and provenance
- Declaration digest or revision: <hash or revision of the approved declaration>
- Approval evidence: <reference>
- Policy and control versions; agent, tool, build and configuration versions: <…>
- Material amendments: <who, when, what, why, approval, effectivity> (new version or appended record; never alter the approved version)
- Evidence export / audit package: <location, integrity mechanism, retrieval instructions>

## 11. Findings and learning
- What differed from the declaration, and was it authorized?
- Was the intended outcome achieved, by evidence?
- What failed, nearly failed, or worked unexpectedly well? (include what people experienced, (H))
- Corrective or preventive action: <owner, date, verification>
- Should this template, a control or the work item change? Route through normal change control.

## 12. Work-item adapters (add fields; never replace sections 1–11)
- AI-DLC activity: lifecycle stage · artifact created or changed · human and agent responsibilities · handoffs and evidence · exit criteria
- Specification: spec ID and version · normative requirements · interfaces · acceptance criteria · traceability
- SAFe Feature / Feature Hypothesis: benefit hypothesis · leading indicators · guardrails · MVP · experiment method · decision rule · evidence review date
- User Story: statement · Given/When/Then · prohibited behaviour · Definition of Done additions · release constraints

## 13. Trunks (pluggable modules; the front matter `trunks:` lists what was composed in)
Core: <one sentence: which trunks this change composes in, and why>

The canopy stands on its own. It is the 13 tagged lens lines in §1–§5: seven CLA3ASIQ systems lenses (C, L, A, 3A, S, I, Q) and six HUMS humanity domains. The canopy decides what is asked; the trunks decide how deep. It is always asked in full and is never part of any trunk. There is no canopy without trunks, and no new trunk without a strong canopy.

Trunk 1 · Business logic (core) is the depth of §1–§11: identity, position, actors and their authority, invariants, evidence and reconciliation. It is always present.

Evidence so far: all tests are a document-level reading by the author with an AI, most often re-read with hindsight insights. None is a blind test, and no reader has yet run ASHA on their own product. This repo and related LinkedIn posts are invites for you to test.

A trunk module is a separate file with a manifest (trunk_id, trunk_version, requires_core, kind, status, tag, inv_prefix, parent) plus its block and its rules written as data. kind is practice (adds invariants, signals and checks), perspective (a lens that adds no required lines and can only warn) or reference (a scored item list, reserved for a later version). A sub-trunk names its parent; depth is capped at two. Compose the modules you want into this file with compose.py: it inlines each block between marker comments and pins its SHA-256 digest in the front matter, so a reviewer sees one file and any later edit to a block is detectable. Delete a block and its pin together to turn a trunk off.

<!-- asha:slot id=lean_agile -->

<!-- asha:slot id=knowledge_flow -->

<!-- asha:slot id=field_values -->

<!-- asha:slot id=agent_staff -->

<!-- asha:slot id=social_value -->

<!-- asha:slot id=earth -->

<!-- asha:slot id=info_commons -->

### Trunks still to grow (with partners)
- Cultural sensitivity intents: what an AI must honor for a community, built alongside community-led work such as Local Contexts' Traditional Knowledge Labels.
- Fairness and model validity.
- Positive social value: the good a product does, and for whom (a sub-trunk under social_value).
- Work and livelihoods: what a product does to jobs, wages and the entry-level rungs where people learn a trade.
- Care for vulnerable users: age, emotional dependency and companionship by design.
- Your domain.

Canopy checks (data; the Reviewer and the SPA read these; always asked in full):
```asha-checks
{"id": "CA-Q01", "part": "canopy_systems", "depth": "first_pass", "kind": "statement", "at": "tag:C@1", "ask": "(C) Who could misuse what, to what end?"}
{"id": "CA-Q02", "part": "canopy_systems", "depth": "first_pass", "kind": "statement", "at": "tag:L@1", "ask": "(L) What is the root cause, and where does the waiting or waste sit?"}
{"id": "CA-Q03", "part": "canopy_systems", "depth": "first_pass", "kind": "statement", "at": "tag:A@1", "ask": "(A) As which role, needing which outcome, so that what benefit?"}
{"id": "CA-Q04", "part": "canopy_systems", "depth": "first_pass", "kind": "statement", "at": "tag:3A@1", "ask": "(3A) What would the agent do, and what does nothing yet say it may or may not do?"}
{"id": "CA-Q05", "part": "canopy_systems", "depth": "first_pass", "kind": "statement", "at": "tag:S@1", "ask": "(S) Where else does the same problem repeat?"}
{"id": "CA-Q06", "part": "canopy_systems", "depth": "first_pass", "kind": "statement", "at": "tag:I@1", "ask": "(I) Which data is at the center, and where does it come from?"}
{"id": "CA-Q07", "part": "canopy_systems", "depth": "first_pass", "kind": "statement", "at": "tag:Q@1", "ask": "(Q) Which step gives different results from run to run?"}
{"id": "CA-Q08", "part": "canopy_humanity", "depth": "first_pass", "kind": "statement", "at": "tag:H: Who We Are@1", "ask": "(H: Who We Are) Who does this touch, by role?"}
{"id": "CA-Q09", "part": "canopy_humanity", "depth": "first_pass", "kind": "statement", "at": "tag:H: Purposes@2", "ask": "(H: Purposes) Why can't the people affected wait?"}
{"id": "CA-Q10", "part": "canopy_humanity", "depth": "first_pass", "kind": "statement", "at": "tag:H: Actions@3", "ask": "(H: Actions) What will people see, keep or be able to do?"}
{"id": "CA-Q11", "part": "canopy_humanity", "depth": "first_pass", "kind": "statement", "at": "tag:H: Senses@5", "ask": "(H: Senses) What must people be able to perceive?"}
{"id": "CA-Q12", "part": "canopy_humanity", "depth": "first_pass", "kind": "statement", "at": "tag:H: How We Work@5", "ask": "(H: How We Work) What must still work under pressure?"}
{"id": "CA-Q13", "part": "canopy_humanity", "depth": "first_pass", "kind": "statement", "at": "tag:H: Health@5", "ask": "(H: Health) What load can people sustain?"}
```

Trunk 1 checks (data; first pass):
```asha-checks
{"id": "BL-Q01", "part": "business_logic", "depth": "first_pass", "kind": "statement", "at": "line:Core:@1", "ask": "What is broken or missing, and for whom?"}
{"id": "BL-Q02", "part": "business_logic", "depth": "first_pass", "kind": "statement", "at": "line:Abuse case:", "ask": "What is the worst plausible thing an attacker or a failure could do?"}
{"id": "BL-Q03", "part": "business_logic", "depth": "first_pass", "kind": "statement", "at": "line:Core:@3", "ask": "What observable result is intended?"}
{"id": "BL-Q04", "part": "business_logic", "depth": "first_pass", "kind": "statement", "at": "line:- [excluded] (3A)", "ask": "What must the agent never do or decide here?"}
{"id": "BL-Q05", "part": "business_logic", "depth": "first_pass", "kind": "statement", "at": "key:position.defaults", "ask": "What holds when nobody configures anything?"}
{"id": "BL-Q06", "part": "business_logic", "depth": "first_pass", "kind": "statement", "at": "key:information_assets", "ask": "Which data does it touch or create?"}
{"id": "BL-Q07", "part": "business_logic", "depth": "first_pass", "kind": "statement", "at": "key:participants.served", "ask": "Who relies on its output without running it?"}
{"id": "BL-Q08", "part": "business_logic", "depth": "first_pass", "kind": "statement", "at": "key:approver", "ask": "Which person approves it (never the authoring agent)?"}
{"id": "BL-Q09", "part": "business_logic", "depth": "first_pass", "kind": "statement", "at": "key:actors.automation", "ask": "Which jobs or rules act without a person, and is their actor recorded?"}
{"id": "BL-Q10", "part": "business_logic", "depth": "first_pass", "kind": "statement", "at": "key:agent.must_not", "ask": "What must the agent never touch, do or decide?"}
{"id": "BL-Q11", "part": "business_logic", "depth": "first_pass", "kind": "statement", "at": "key:agent.gate_bypasses", "ask": "Which documented routes go around the approval gate?"}
{"id": "BL-Q12", "part": "business_logic", "depth": "first_pass", "kind": "statement", "at": "key:agent.stop_undo_refuse", "ask": "How does a person stop, undo or refuse what it does?"}
{"id": "BL-Q13", "part": "business_logic", "depth": "first_pass", "kind": "invariant", "at": "inv:INV-02", "ask": "Does the agent never approve, merge or ship its own change?"}
{"id": "BL-Q14", "part": "business_logic", "depth": "first_pass", "kind": "invariant", "at": "inv:INV-08", "ask": "Can a person always stop, undo or refuse the agent's action?"}
{"id": "BL-Q15", "part": "business_logic", "depth": "first_pass", "kind": "statement", "at": "line:Core:@7", "ask": "What is recorded so someone who was not there can rebuild what happened (actor, decision basis, denials, before-state first)?"}
{"id": "BL-Q16", "part": "business_logic", "depth": "first_pass", "kind": "statement", "at": "sig:SIG-01", "ask": "What success signal, measured by something other than the agent?"}
```

## Profiles (audit depth chosen per change)
| Profile | Use | Required lines |
|---|---|---|
| lite | low-risk story, experiment, docs-only | identity, work item, §1 Core, §3, §4 (3A and H: Actions), §6 INV-02 and INV-08, §8 SIG-01, §9 disposition. All other lines may be N/A with a reason. Proposed ASHA minimum line set (GAP-92). |
| standard | normal feature, spec or AI-DLC activity | lite plus all of §1–§6, position, participants, agent block, execution, §7 envelope and one event class per lens, §9 per-lens rows |
| high_assurance | high-impact, regulated, sensitive data, production, autonomous | standard plus approval evidence, named independent verifier, integrity controls, retention rule, rollback or compensation, exception process, §10 digest |

Trunks are opt-in per change at any profile. Once a trunk is declared in `trunks:`, its block and invariants are required lines.

At high_assurance, a release that composes social_value cannot move to active while its verdict is fail or UNKNOWN. accepted_with_benefit can move to active only with the risk-benefit judgement attested and no conflict-tier failure.

A profile must not weaken mandatory organizational policy.

## Depth and scores (0–5)
`depth: first_pass` asks the checks marked first_pass in each asha-checks block, plus each trigger check whose condition holds. `depth: full` asks every check: the marked ones, every invariant of each composed trunk, and every field of its block. The canopy is always asked in full.

Each check scores 0–5. A statement: unfilled, a placeholder or UNKNOWN 0 · answered without evidence 3 · answered with one piece of evidence (a source, a reference, a measurement, a named verifier) 5. A status (gates, layers): pass or covered 5 · partial 3 · fail or gap 1 · UNKNOWN 0. N/A with a reason, and checks not asked at this depth, are left out.

In describe mode an invariant scores by its document-level verdict: Declared 5 · Partly declared 3 · Contradicted by docs or Documented Fail risk 1 · Unknown 0 · N/A left out.

Each part scores the mean of its checks, 0–5, shown with its coverage (the share answered). The parts are the canopy's systems side, its humanity side, and every composed trunk; Trunk 1 is always composed. The tree score is the plain mean of the parts: every part counts the same, because there is no canopy without trunks and no new trunk without a strong canopy. The weakest part is always shown beside the tree score.

A score never decides a verdict. Blocking rules (a conflict-tier failure, a fail verdict, an ERROR) apply whatever the score. A first pass can find a fail or end UNKNOWN; it never gives a pass. Scores at first_pass and at full are reported separately and never compared.

## Validation rules (draft; ASHA rules A-xx, audit rules AI-xx)
Structural (ERROR when active, per profile):
- AI-01 template and schema versions are supported.
- AI-02 stable ID, versions, status, work item, intent statement, environment, initiator, executor, owner, authority source present.
- AI-03 allowed and prohibited actions, at least one invariant or N/A reason, stop conditions for autonomous or consequential action.
- AI-04 no placeholders (`<…>`, `[value]`, `TBD`, empty) in lines the profile requires.
- AI-05 every timestamp carries an offset or is defined as UTC.
- AI-06 every invariant names verification and a failure response.
- AI-07 every success signal is observable and names a measurement source that is not the agent.
- AI-08 reconciliation exists after execution; Unknown or missing evidence never counts as Pass.
- AI-09 the approved version stays available; amendments are append-only or versioned.
- A-01 every content line carries a tag from the permitted set; each section starts with a Core sentence.
- A-02 the approver is a human and is not the authoring agent; INV-02 is present and unmodified.
- A-03 every number, date and named trigger has a source in the Sources block.
- A-04 INV-01 to INV-09 are all present and unmodified; a trunk's invariants are INV-<PREFIX>-nn and appear only when that trunk is composed in; your own extra invariants are numbered from INV-10 upward.
- A-05 describe mode: refutation_review is filled before status moves past draft; document-level verdicts are not reported as Pass or Fail.
- A-06 actors.automation lists every documented job or rule that acts without a person, or says none; each states whether the actor is recorded.
- A-07 every trunk named in `trunks:` has its block between asha:trunk markers and a pin in `trunk_pins:`; a block with no pin or a pin with no block is an ERROR.
- M-01 module integrity: each block's SHA-256 equals its pin and its marker; a mismatch means the trunk changed after composing (ERROR when approved or active, else WARNING).
- M-02 no trunk block defines or redefines INV-01 to INV-09 or the core verdicts.
- M-03 a trunk's invariants use only its own prefix; kind, status and requires_core are valid; depth of parent links is at most two.
- M-04 a perspective trunk adds no INV or SIG lines and produces warnings only.
- M-05 a practice trunk that blocks does so only through its own invariants and rules; it never changes the warn-never-block rule for (H: …) lines in the core.
- Trunk rules: each composed trunk lists its own rules as data in an asha-rules block; the reviewer reads them. Rule ids are the trunk's own (LA-, KF-, FV-, AS-).
- AI-10 every invariant lists its documented exceptions, or "none documented".
- VB-01 asha_version, asha_build and every trunk version and pin in a record match a published build, listed in rules/builds.json; a record with no build stamp is read as an earlier build and only warned.
- A-04 (as data) INV-01 to INV-09 are each present at full depth (INV-02 and INV-08 at first pass), each carries its own lens tag (INV-02 may carry (A) when no AI agent exists), and none is defined twice.
- EV-01 Closed at in §9 names its source; a describe record is never closed.
- EV-02 every ticked event class (- [x]) names where its record is: a footnote, a link, or a source after a dash.
- AD-01 answers_digest: SHA-256 of the record with the answers_digest line removed and trailing spaces trimmed, recorded when a person attests; a mismatch means an answer changed after attestation (ERROR when approved or active, else WARNING).
Warnings (never block, per ASHA GAP-86): a missing or N/A (H: …) line without a reason; the (3A) tag is not counted as an unsourced number (GAP-88); a filled copy still carries the known_gaps block (GAP-96); high_assurance without independent verification, integrity, retention or rollback.
Severities: ERROR (not fit to activate) · WARNING (accountable review needed) · INFO. Level S in trunk rules is read as ERROR. The Reviewer (engine/review.mjs) runs every trunk rule and built-in check, and says each finding in plain words: what is wrong, where, and what to do. Validator output is itself evidence, linked to the declaration version it checked. A structural pass proves the file is complete, not that the system obeys it.

Core rules (data; the Reviewer reads these):
```asha-rules
{"id": "VB-01", "check": "builtin", "name": "versions_real", "level": "E", "message": "asha_version, asha_build and every trunk version and pin must match a published build (rules/builds.json)."}
{"id": "A-04", "check": "builtin", "name": "core_invariants", "level": "E", "message": "INV-01 to INV-09 are present, each with its own lens tag, each defined once, never renumbered."}
{"id": "EV-01", "check": "builtin", "name": "closed_at_source", "level": "E", "message": "Closed at needs a source, and a describe is never closed."}
{"id": "EV-02", "check": "builtin", "name": "event_ticks_source", "level": "E", "message": "every ticked event class names where its record is."}
```

## Sources
[^1]: <source for every number, date and named trigger above>

---
# MERGE NOTES (delete in your copy)
What came from ASHA: dual-layer tagging on every line; the Core sentence per section; the nine fixed invariants; the floor, information_assets and agent blocks; declare and describe modes; the success-signal source rule; the known-gaps block; warn-never-block for humanity lines.
What came from Audit: identity and lifecycle fields; time and space position; participants with identity evidence; authority detail (autonomy level, stop path, escalation, delegation, expiry); invariant columns (scope, enforced by, failure response); the event envelope and event classes; preconditions and failure handling; reconciliation with Pass/Fail/Unknown and independence; change control; adapters; profiles; validator rules.
Where they disagreed, and what this draft chose (all open to your decision):
1. ASHA says `test: pending`; Audit wants a named verification method. Draft: "verified by:" must name a method before status moves to approved.
2. ASHA humanity lines warn and never block; Audit makes missing controls ERROR. Draft: only (H: …) lines warn; everything else follows Audit. G-M2 asks whether high_assurance may block on them.
3. ASHA `describe` is one built option per file with describer maker|seller|user|independent; Audit treats describe as reconstruction by an independent describer. Draft keeps ASHA's four describer values and adds `reconcile` as a third mode.
4. ASHA Problem and Constraints sections stay; Audit "purpose and outcome" is split across §1, §3 and §8 so that SIG lines keep ASHA's source rule.
5. Section numbers differ from both parents. The mapping table above is the only link; renumbering is cheap if you prefer parent numbers.

# CHANGES within ASHA 0.5.0: build 2026-12-04 (delete in your copy; ASHA version unchanged)
0. Amended the same day: "Not for", what you may say after using ASHA, and where to send feedback, in About this template; §6 and §9 say a describe gives invariants document-level verdicts and is never closed.
1. Social value 0.3.9: low-risk exits (read_only, acts_in_world, public_data_only) asked first; they take G4, G10 and G14 out (G-M77). Rule SV-08 catches an exit that contradicts a gate.
2. Core rules as data: VB-01 versions and pins must be real; A-04 INV-01 to INV-09 never renumbered; EV-01 Closed at needs a source; EV-02 ticked event classes name their record.
3. Known gaps G-M78 to G-M82 logged from a run on a public MCP server.

# CHANGES within ASHA 0.5.0: build 2026-11-30 (delete in your copy; ASHA version unchanged)
1. Known gaps brought up to date: G-M70 resolved (first-pass path defined), G-M12 partly resolved (built-ins implemented in the Reviewer). No trunk changed.

# CHANGES within ASHA 0.5.0: build 2026-11-29 (delete in your copy; ASHA version unchanged)
1. The canopy stands on its own. depth: first_pass | full, with the first-pass checks as data in each part. Scores 0–5 per check, part and tree. Every trunk moved a patch version for its checks; social_value 0.3.8.

# CHANGES within ASHA 0.5.0: build 2026-11-28 (delete in your copy; ASHA version unchanged)
1. Rejoined eight lines split by the PDF rebuild; Social value's ladder now lists designed_in. Evidence label added to the header and §13. Scope statement and trunk guide added above §1. Reviewer built: harm_falls_on per failing Social value gate; answers_digest (G-M18 resolved). field_values 0.1.2, agent_staff 0.1.1, social_value 0.3.7. No question, field or rule changed.

# CHANGES within ASHA 0.5.0: Trunks 7 and 8 added (delete in your copy; ASHA version unchanged)
1. A scan of 2026 news found two areas no trunk covered: the physical footprint of products (energy, water, land, materials) and the shared pool of trust (provenance, impersonation, elections).
2. Trunk 7 · Earth (practice, draft, 0.1.0): footprint per unit and at scale, locality, rebound, proportionality, measurement, offsets; INV-EA-01 to INV-EA-05; SIG-EA-01 to SIG-EA-03; rules EA-01 to EA-04.
3. Trunk 8 · Information commons (practice, draft, 0.1.0): provenance, likeness, scale of synthesis, checkability, source reciprocity, elections and crises, feedback loops, correction; INV-IC-01 to INV-IC-05; SIG-IC-01 to SIG-IC-03; rules IC-01 to IC-03.
4. Trunks still to grow: work and livelihoods; care for vulnerable users. Known gaps G-M71 to G-M76 added.

# CHANGES within ASHA 0.5.0: social_value 0.3.3 → 0.3.4 (delete in your copy; ASHA version unchanged)
1. Tested on nitrogen fertilizer (with 4R Nutrient Stewardship as the reference) and on frameworks used with refugees (Do No Harm, the Core Humanitarian Standard), plus biometric refugee registration.
2. New gate G13 relationships: connectors, dividers, distribution and legitimisation. New gate G14 custody: the holding chain and orphaned stock.
3. G1 remote parties, participation, power_asymmetry. G2 dose_context. G7 options_considered. G8 onward_transfer, permanent_identifiers, consent_withdrawal. G11 language. G12 safe_from_retaliation and insider_warnings.
4. INV-SV-18 to INV-SV-22; event classes for insider warnings and custody; rules SV-02, SV-06, SV-07 updated. Known gaps G-M23 updated; G-M60 to G-M69 added and resolved; G-M70 added.

# CHANGES within ASHA 0.5.0: social_value 0.3.2 → 0.3.3 (delete in your copy; ASHA version unchanged)
1. Tested on a book with workshops and browser tools (the first idea product) and on carbon finance integrity practice as the reference.
2. product_kind; rung designed_in; for idea products text_only is tier clearance. G4 visible_to_affected. G1 excluded parties, consent_quality and consent_holder.
3. benefit counterfactual and counted_once; attester_incentives. G5 displacement; G7 downstream_claims; G8 reversal_reserve. New gate G12 redress.
4. INV-SV-15 to INV-SV-17; event class for grievances; rules SV-02, SV-03, SV-06, SV-07 updated. Known gaps G-M23, G-M42 updated; G-M49 to G-M59 added and resolved.

# CHANGES within ASHA 0.5.0: social_value 0.3.1 → 0.3.2 (delete in your copy; ASHA version unchanged)
1. Tested on antibiotics and the AK-47: two physical products chosen to find where the trunk breaks.
2. G1: party future, consent none_possible, harm_shape and a named steward. G6: stewardship (graded access, monitoring, use targets). Diffuse cumulative harm under stewardship is tier clearance, not conflict.
3. G3: enforcement by jurisdiction; the weakest rung where it is sold counts. G8: harm_reversible_after_withdrawal.
4. intended_function_harms_others with holding_controls (who may hold, transfer records, tracing). risk_benefit holds one attested judgement per perspective; contested benefit cannot be accepted on one view.
5. INV-SV-11 revised; INV-SV-12 to INV-SV-14 added; rules SV-02, SV-03, SV-05, SV-06 updated. Known gaps G-M23 updated, G-M43 to G-M48 added and resolved.
Version note: the trunk stays in the 0.3 line so that it is not confused with ASHA 0.4, which readers already have.

# CHANGES within ASHA 0.5.0: social_value 0.3.0 → 0.3.1, field_values 0.1.0 → 0.1.1 (delete in your copy; ASHA version unchanged)
1. Orientation stated in each trunk: Field_Values is entity-oriented (what one party gets); Social value is network-oriented (how value and harm travel between parties). Network view named: Vasudhaiva Kutumbakam, the world is one family.
2. Social value: benefit split into per_party_value (scored with Field_Values where composed) and network_effects (spill_over, shared_harm).
3. G-M25 rewritten. Pins for both trunks recomputed over the blocks as printed here (G-M18).

# CHANGES within ASHA 0.5.0: social_value 0.2.0 → 0.3.0 (delete in your copy; ASHA version unchanged)
1. Tested against traffic signal design practice as the reference (Vienna Convention, MUTCD, conflict monitors, ITE clearance intervals, accessible pedestrian signals).
2. New gate G10 runtime_safety: independent monitor that can override, what it covers, safe state, and whether the safe state survives removing the controller or the monitor.
3. New gate G11 human_interface: handover time sized to human limits, signal meaning that follows convention, redundant channel for the least able user.
4. G7 adds behavioural_adaptation. G9 adds monitor_blinded.
5. Severity tiers conflict > clearance > flow on every failing gate; a conflict-tier failure blocks regardless of benefit; accepted_with_benefit excludes conflict-tier failures.
6. INV-SV-09 to INV-SV-11, event classes for overrides and handovers, SIG-SV-05; rules SV-02, SV-05, SV-06, SV-07 updated.
7. Known gaps G-M23 and G-M29 updated; G-M36 to G-M42 added.

# CHANGES within ASHA 0.5.0: social_value 0.1.0 → 0.2.0 (delete in your copy; ASHA version unchanged)
1. Stress-tested on an autonomous pentest platform and on AI-assisted insulin delivery, regulated and DIY.
2. G3: risk_bearer per line (self, others, dependants, both); new top rung physical_or_external. G4 now fails only for harm to others or dependants, records self-regarding risk as informed choice, and asks where a bypass is logged.
3. G1 consent values self, proxy, gatekeeper, no. G6 adds change_control; version_in_use added at the top. G7 adds operator_competence. G8 rates the recall remedy on the ladder.
4. New gate G9 composition. New benefit block and risk_benefit judgement; new verdict accepted_with_benefit.
5. INV-SV-07 (block only after benefit is weighed) and INV-SV-08 (combinations name their validator) added; SIG-SV-04 added; rules SV-02, SV-03, SV-05, SV-06, SV-07 updated.
6. Known gaps G-M19, G-M20, G-M23, G-M25 updated; G-M27 to G-M35 added, most resolved by this trunk.

# CHANGES ASHA 0.4.0 → 0.5.0 (delete in your copy)
1. Trunk 6 · Social value added (practice, draft, 0.1.0): a First Do No Harm release gate for cognitive products, eight gates, INV-SV-01 to INV-SV-06, SIG-SV-01 to SIG-SV-03, rules SV-01 to SV-07. `trunks:` accepts `social_value`.
2. `enforced:` gains `text_only` (G-M22 resolved).
3. Rule M-05 added. Profiles: a high_assurance release blocks on a social_value verdict of fail or UNKNOWN.
4. The abuse-of-intent questions (operator as adversary, release as the unit) are folded into gates G4 and G8, not shipped as a separate perspective trunk.
5. Known gaps G-M16 to G-M26 added.

# CHANGES ASHA 0.3.1 → 0.4.0 (delete in your copy)
1. Trunks are now modules: a file with a manifest, composed into one flat file by compose.py, each block pinned by SHA-256 (§13, rules A-07, M-01 to M-04).
2. Per-trunk invariant prefixes (INV-LA-01, INV-KF-01, INV-FV-01 …) replace the reserved INV-10 to INV-19 range; your own invariants now start at INV-10 (G-M8 resolved).
3. Trunk rules are data inside each trunk block; FV-01 to FV-06 moved out of the core into the Field_Values module.
4. New trunk kind perspective, and the first perspective trunk: Agent as Staff (AS-01 to AS-03, warnings only).
5. 0.3.x files are not rewritten; the reviewer reads them under the 0.3 rules.

# CHANGES ASHA 0.3.0 → 0.3.1 (delete in your copy)
1. Trunk 4 · Field_Values added to §13 (draft, untested): FVA v0.2 pointer block, (V: primitive) tag, INV-18 and INV-19, SIG-09 and SIG-10, rules FV-01 to FV-06. `trunks:` accepts `field_values`.
2. Tags line, header and known gaps updated (G-M7, G-M11). Canopy unchanged: two flanks, now four trunks.

# CHANGES merge draft 0.0.3 → ASHA 0.3 (delete in your copy)
1. Named ASHA 0.3. Front matter: `asha_version: 0.3.0`; `template_version` is gone; `width_from` records the ASHA v0.1 parent.
2. The header carries the expansions: ASHA, CLA3ASIQ™ and HUMS™ (Human as Universal Modeling System), in the published wording; humanity domains follow ASHA's order.
3. Known gaps: G-M1 updated; G-M10 added (numbering against the ASHA roadmap).

# CHANGES merge draft 0.0.2 → 0.0.3 (delete in your copy)
1. Shape moved from a T to a canopy with trunks. Front matter `trunks:` declares which trunks apply.
2. §13 Trunks added: trunk 2 Lean and Agile guardrails (change budget, confirmation budget, INV-10 to INV-13) and trunk 3 knowledge flow on the SECI model (INV-14 to INV-17).
3. INV-10 to INV-19 reserved for trunks; your own extra invariants now start at INV-20 (was INV-10).
4. Header states the audit first cut: business logic, not CWE/CVE or SP 800-53 catalogs.
5. Validator rule A-07 added; A-04 updated. Known gaps G-M7 to G-M9 added.

# CHANGES merge draft 0.0.1 → 0.0.2 (from pilot 1 on a real system and its fresh-reader review; delete in your copy)
1. `agent` block became `actors`: an automation list (each job or rule, trigger, whether the actor is recorded, stop switch) plus an `agent` sub-block that may be `none`. Reason: the pilot system had no AI agent but has jobs that decide and act without a person.
2. INV-02 has a rule for systems with no AI agent: record the people form and the automation form separately.
3. Extra invariants are allowed as INV-10 onward (from merge draft 0.0.3 and ASHA 0.3: INV-20 onward); the nine fixed ones are never renumbered or dropped.
4. Every invariant lists its documented exceptions. Reason: the access-limit and approval-gate promises each had documented routes around them that the first draft missed.
5. `position.defaults` asks what holds when nobody configures anything. Reason: drafts were open to every department by default, and the first declaration assumed the opposite.
6. `approval_gate` gained `gate_bypasses`.
7. Participants split into `operators` and `served`.
8. `risk_classified_by` and `refutation_review` fields. Describe mode needs a fresh-reader review before leaving draft.
9. Describe-mode verdicts: Declared, Partly declared, Unknown, Contradicted by docs, Documented Fail risk.
10. Event classes: automated decisions with the actor recorded; denials recorded, not only shown.
11. Section 7 names the envelope fields to ask maintainers about first.
12. Validator rules A-04, A-05, A-06 and AI-10 added.
