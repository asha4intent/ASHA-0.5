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
  lean_agile: 0.1.1 sha256:7b7ef2e39078dd6301a3441727f576bacaf74d4cda0fab1f716a3982f5023bb4
  knowledge_flow: 0.1.1 sha256:a0b9d9c5185d626b66946dc02277657f8f7770908dfa0f2232c9b8d9db59cbbb
  field_values: 0.1.3 sha256:4df6fc90cadd7190e88242ba9e02000aa835bb83d6419de4c0f851957d9f8464
  agent_staff: 0.1.2 sha256:774538fb62c3308a8801aed62130190c912dfba68bcb462626aa0550c723cf68
  social_value: 0.3.9 sha256:b77b17465ecfdd95abfea753a6d2823eba23791d7f7b1d280ba72aa3d8ee06d1
  earth: 0.1.1 sha256:1b58046693b09be2b9dd271bbb6692891e78c49b44e8cad21f5f87ebe44f9d8c
  info_commons: 0.1.1 sha256:7e513fb9eb06145b18254d2798451420fdd226cbd3463fb43222cfac66b49202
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

<!-- asha:trunk id=lean_agile version=0.1.1 kind=practice prefix=LA sha256=7b7ef2e39078dd6301a3441727f576bacaf74d4cda0fab1f716a3982f5023bb4 -->
### Trunk: Lean and Agile guardrails for the agent (draft, untested)
Anchors: Agile Manifesto principles "Simplicity--the art of maximizing the amount of work not done--is essential" and sustainable pace; Lean principles: eliminate waste, build quality in, respect people, optimize the whole.
The width's (L) and (A) lenses ask the Lean and Agile questions. This trunk proves the answers on every run.

```yaml
lean_agile:
  change_budget:                          # (L) curtail code bloat: the work not done is the cheapest work
    max_net_lines_added: <n, or N/A — reason>
    max_files_touched: <n>
    new_dependencies_allowed: <0 | named list, each with the need it serves>
    new_abstractions_allowed: <0 | named, each with the second caller that needs it today>
    reuse_first: <search existing code and libraries before writing new; record what was reused, or why not>
    deletion_credit: <lines removed count against lines added; dead code in touched files is removed>
    scope_lock: <only the behaviours named in §3; anything else is a new intent, not a bigger diff>
  confirmation_budget:                    # (H: Health, H: Senses) ask people within their cognitive load
    max_confirmations_per_change: <n>
    max_asks_per_person_per_day: <n>
    batch_rule: <related questions go in one ask; never drip-feed>
    first_line_states: [decision needed, default if no answer, what changes either way, reversible or not]
    reviewable_size: <one ask covers at most <n> lines or <n> minutes of reading; larger → split the change>
    decide_and_log: [<reversible, low-risk choices already covered by policy: decide, record, do not ask>]
    always_ask: [<irreversible actions, money, access, personal data, anything near a §4 non-goal>]
```

- INV-LA-01: (L) The agent's change stays within change_budget; an overrun stops the run and raises one ask with the reason · scope: every agent change · exceptions: none documented · enforced: prevent (diff-size check in the pipeline) · verified by: pending · on failure: stop
- INV-LA-02: (L) No new dependency or abstraction enters without its named need · scope: every agent change · exceptions: <…> · enforced: review (dependency and structure diff) · verified by: pending · on failure: reject the addition
- INV-LA-03: (A) Every added line traces to a §3 result or to a test; untraced code is removed before review · scope: every agent change · exceptions: <…> · enforced: review · verified by: pending · on failure: rollback the untraced part
- INV-LA-04: (H: Health) No person gets more confirmations than the budget allows, and every ask leads with decision, default, impact and reversibility · scope: every human confirmation the agent requests · exceptions: always_ask items may exceed the daily cap, and are logged · enforced: detect (ask log) · verified by: pending · on failure: pause, batch, re-ask once

Event classes (add to §7):
- [ ] (L) Change budget evaluated: lines added and removed, files touched, dependencies and abstractions added
- [ ] (H: Health) Confirmation requested: who, size in lines, time to decide, answer, whether it was batched
- [ ] (H: Senses) Decided-and-logged choice made without asking, with the policy that allowed it

Success signals (add to §8):
- SIG-LA-01: (L) median net lines per accepted agent change <comparator> <threshold> by <date or PI> — baseline: <…> — measured by: repository history, not the agent
- SIG-LA-02: (H) confirmations per change ≤ budget, and median time to decide <threshold> — baseline: <…> — measured by: ask log
- SIG-LA-03: (H) rubber-stamp rate: approvals given faster than the diff could be read <comparator> <threshold> — baseline: <…> — measured by: ask log against diff size. A high rate is a load problem in the design, not a failing of the people approving.

Trunk rules (data; the Reviewer reads these):
```asha-rules
{"id": "LA-01", "check": "block_present", "block": "lean_agile", "level": "E", "message": "lean_agile is declared but its lean_agile: block was not found."}
{"id": "LA-02", "check": "invariants_present", "ids": ["INV-LA-01", "INV-LA-02", "INV-LA-03", "INV-LA-04"], "level": "E", "message": "lean_agile is declared but this invariant is absent."}
```

First-pass checks (data; the Reviewer and the SPA read these):
```asha-checks
{"id": "LA-Q1", "part": "lean_agile", "depth": "first_pass", "kind": "statement", "at": "key:lean_agile.change_budget.max_net_lines_added", "ask": "How many net lines may the agent add?"}
{"id": "LA-Q2", "part": "lean_agile", "depth": "first_pass", "kind": "statement", "at": "key:lean_agile.change_budget.new_dependencies_allowed", "ask": "Which new dependencies may it add, each with its need?"}
{"id": "LA-Q3", "part": "lean_agile", "depth": "first_pass", "kind": "statement", "at": "key:lean_agile.change_budget.scope_lock", "ask": "What keeps the change to the behaviours named in §3?"}
{"id": "LA-Q4", "part": "lean_agile", "depth": "first_pass", "kind": "statement", "at": "key:lean_agile.confirmation_budget.max_confirmations_per_change", "ask": "How many confirmations may one change ask of a person?"}
{"id": "LA-Q5", "part": "lean_agile", "depth": "first_pass", "kind": "statement", "at": "key:lean_agile.confirmation_budget.always_ask", "ask": "What must the agent always ask about?"}
```
<!-- /asha:trunk id=lean_agile -->

<!-- asha:trunk id=knowledge_flow version=0.1.1 kind=practice prefix=KF sha256=a0b9d9c5185d626b66946dc02277657f8f7770908dfa0f2232c9b8d9db59cbbb -->
### Trunk: Knowledge flow, SECI (proposed, untested)
Model: SECI knowledge creation (Nonaka and Takeuchi, 1995): Socialization, Externalization, Combination, Internalization.
Chosen over the data → information → knowledge → wisdom ladder because intent work is mostly the move from tacit know-how to explicit text, and back into people.

```yaml
knowledge_flow:
  socialize:                              # tacit → tacit · (H: How We Work)
    know_how_holders: [<role, what they know that is not written down>]
    sessions_before_writing: <pairing, walkthrough, shadowing, or none — reason>
  externalize:                            # tacit → explicit · (I)
    assumptions_made_explicit: [<assumption, who confirmed it>]
    still_tacit: [<know-how not yet written; who holds it>]
  combine:                                # explicit → explicit · (I)(3A)
    sources_allowed: [<repositories, documents, datasets, with versions>]
    sources_forbidden: [<…>]
    lineage_record: <how the agent records which source fed which output>
    conflict_rule: <on disagreement — flag and ask | prefer a named source | stop>
  internalize:                            # explicit → tacit · (H: Senses)(A)
    who_must_understand: [<role>]
    understanding_check: <walkthrough, explain-back, or none — reason>
    learning_capture: <where lessons go — §11, runbook, onboarding>
```

- INV-KF-01: (I) Every agent output that combines sources names them, with versions · scope: every agent output · exceptions: <…> · enforced: detect (lineage record) · verified by: pending · on failure: block until sourced
- INV-KF-02: (I) Know-how the agent lacks is declared as a gap, never filled by a guess · scope: every agent run · exceptions: none documented · enforced: review · verified by: pending · on failure: stop and ask a know-how holder
- INV-KF-03: (I) When sources conflict, the agent follows conflict_rule and records the conflict · scope: every combine step · exceptions: <…> · enforced: detect · verified by: pending · on failure: escalate
- INV-KF-04: (H: Senses) Before closing, at least one named role can explain what changed and why without the agent · scope: every change at standard or high_assurance · exceptions: <…> · enforced: review (explain-back) · verified by: pending · on failure: §9 people impact marked Exception

Event classes (add to §7):
- [ ] (I) Source used, with version, and the output it fed
- [ ] (I) Source conflict detected, and the rule applied
- [ ] (I) Knowledge gap declared, and who was asked
- [ ] (H: Senses) Understanding check completed, and its result

Success signals (add to §8):
- SIG-KF-01: (I) share of agent outputs with complete lineage <comparator> <threshold> — measured by: lineage record, checked by a person
- SIG-KF-02: (I) gaps declared up front versus gaps found later <comparator> <threshold> — measured by: §11 findings. Gaps found later point to guessing.
- SIG-KF-03: (H) explain-back pass rate for who_must_understand <comparator> <threshold> — measured by: review notes

Trunk rules (data; the Reviewer reads these):
```asha-rules
{"id": "KF-01", "check": "block_present", "block": "knowledge_flow", "level": "E", "message": "knowledge_flow is declared but its knowledge_flow: block was not found."}
{"id": "KF-02", "check": "invariants_present", "ids": ["INV-KF-01", "INV-KF-02", "INV-KF-03", "INV-KF-04"], "level": "E", "message": "knowledge_flow is declared but this invariant is absent."}
```

First-pass checks (data; the Reviewer and the SPA read these):
```asha-checks
{"id": "KF-Q1", "part": "knowledge_flow", "depth": "first_pass", "kind": "statement", "at": "key:knowledge_flow.combine.sources_allowed", "ask": "Which sources may the agent combine, with versions?"}
{"id": "KF-Q2", "part": "knowledge_flow", "depth": "first_pass", "kind": "statement", "at": "key:knowledge_flow.combine.lineage_record", "ask": "How does it record which source fed which output?"}
{"id": "KF-Q3", "part": "knowledge_flow", "depth": "first_pass", "kind": "statement", "at": "key:knowledge_flow.externalize.still_tacit", "ask": "Which know-how is still unwritten, and who holds it?"}
```
<!-- /asha:trunk id=knowledge_flow -->

<!-- asha:trunk id=field_values version=0.1.3 kind=practice prefix=FV sha256=4df6fc90cadd7190e88242ba9e02000aa835bb83d6419de4c0f851957d9f8464 -->
### Trunk: Field_Values (draft, untested) [field_values 0.1.3]
Orientation: entity. It asks what one party gets: a user, a reader, an operator. Trunk 6 Social value is the network view of the same value: how value and harm travel between parties.
Model: the Field_Values primitives V·01 to V·15 (Trust, Tools, Navigation, Access, Speed, Safety, Status, Connection, Memory, Pleasure, Health, Knowledge, Beauty, Time, Meaning), scored before delivery with the Field_Values Advisor (FVA v0.2, an instrument, not canon). V·16 to V·18 (Stability, Courage, Victory) exist only in FVA v0.2: use them only when marked `instrument`.
The width's (H) lens asks who is affected and what they are owed. This trunk asks what value the reader gets, and keeps the self-score honest. FVA scores stay in FVA; this file holds the pointer, the intent and the attestation.

```yaml
field_values:
  fva_version: 0.2                        # 0.1 is /75 over 15 primitives; 0.2 is /90 over 18. Never compare raw totals across versions
  primitives_in_scope: [V·01, V·02, V·03, V·04, V·05, V·06, V·07, V·08, V·09, V·10, V·11, V·12, V·13, V·14, V·15]   # add V·16 to V·18 only as `instrument`
  mode: <Full | Quick>                    # Quick: scores only, rationale and action deferred
  assessed_by: <human role, never the agent; UNKNOWN allowed>
  assessment_ref: <link or id of the FVA export; UNKNOWN allowed>
  total: <n>/<max>                        # copied from the export, never computed here; UNKNOWN allowed
  lowest_three: [<V·ids, copied from the export>]
  unscored: [<V·ids not scored; UNKNOWN, never defaulted to a number>]
  post_delivery_read: <ref, or UNKNOWN>   # FVA is pre-delivery; it does not replace the post-delivery threshold read
  intended_moves:                         # the primitives this change is meant to move: a direction, not a target score
    - primitive: <V·id and name>
      direction: <up | hold>
      evidence_in_artifact: <where a reader would see it>
```

Line grammar: `(V: Navigation) <what the reader needs here, and what in this artifact serves or fails it>[^n]`. Record one observation once, under the primitive it answers most directly. Keep three neighbour pairs apart: Trust/Stability, Safety/Courage, Navigation/Victory.
Evidence rule: an FVA score is a pre-delivery self-assessment, so it is a maker claim (status cap 3) until a person who did not make the artifact scores it. A 5 needs evidence visible in the artifact.

- INV-FV-01: (V: Trust) Field_Values scores are attested by a named person, never by the agent; a score the agent drafted stays a claim until a person attests it · scope: every FVA assessment cited in this file · exceptions: <…> · enforced: review · verified by: pending · on failure: mark the scores UNKNOWN
- INV-FV-02: (V: Trust) A primitive with no evidence or rationale is recorded UNKNOWN, never defaulted to a number · scope: every FVA assessment cited in this file · exceptions: <…> · enforced: detect (export check) · verified by: pending · on failure: strike the score and re-assess

Event classes (add to §7):
- [ ] (V: <primitive>) Assessment made: who, FVA version, mode, and the artifact version scored
- [ ] (V: <primitive>) Re-score after execution, and which primitives moved

Success signals (add to §8):
- SIG-FV-01: (V) primitives named in intended_moves moved in the stated direction <comparator> <threshold> — baseline: <…> — measured by: a second FVA export by a person who did not make the first
- SIG-FV-02: (V) share of in-scope primitives still UNKNOWN <comparator> <threshold> — measured by: FVA export

Trunk rules (data; the Reviewer reads these). FV-03, FV-05 and FV-06 use built-in checks because a plain data rule cannot yet compare two fields (known gap G-M12):
```asha-rules
{"id": "FV-01", "check": "required_keys", "block": "field_values", "keys": ["fva_version", "mode", "assessed_by", "assessment_ref"], "allow_unknown": true, "level": "S", "message": "missing or a placeholder. Fill it or write UNKNOWN."}
{"id": "FV-02", "check": "no_agent_value", "block": "field_values", "key": "assessed_by", "level": "S", "message": "looks like an agent. Scores must be attested by a named person."}
{"id": "FV-02", "check": "invariants_present", "ids": ["INV-FV-01"], "level": "E", "message": "INV-FV-01 (scores attested by a person, never the agent) is absent."}
{"id": "FV-02", "check": "invariants_present", "ids": ["INV-FV-02"], "level": "E", "message": "INV-FV-02 (no evidence, no number) is absent."}
{"id": "FV-03", "check": "builtin", "name": "fva_total", "level": "E", "message": "total, version and maximum must agree (/75 for 0.1, /90 for 0.2)."}
{"id": "FV-04", "check": "info", "level": "I", "message": "Rationale and improvement action per primitive live in the FVA export; this reviewer cannot check them. A person must."}
{"id": "FV-05", "check": "tag_names", "tag": "V", "names": ["Trust", "Tools", "Navigation", "Access", "Speed", "Safety", "Status", "Connection", "Memory", "Pleasure", "Health", "Knowledge", "Beauty", "Time", "Meaning", "Stability", "Courage", "Victory"], "marked": ["Stability", "Courage", "Victory"], "word": "instrument", "level": "E", "message": "is not a Field_Values primitive name."}
{"id": "FV-05", "check": "builtin", "name": "fva_ids", "level": "E", "message": "V ids must exist in the declared fva_version; V·16 to V·18 carry the word instrument."}
{"id": "FV-06", "check": "builtin", "name": "same_text", "tag": "V", "level": "W", "message": "the same observation sits under two primitives."}
```

First-pass checks (data; the Reviewer and the SPA read these):
```asha-checks
{"id": "FV-Q1", "part": "field_values", "depth": "first_pass", "kind": "statement", "at": "key:field_values.assessed_by", "ask": "Which person, not the agent, assessed the value?"}
{"id": "FV-Q2", "part": "field_values", "depth": "first_pass", "kind": "statement", "at": "key:field_values.intended_moves", "ask": "Which primitives should this move, and where would a reader see it?"}
```
<!-- /asha:trunk id=field_values -->

<!-- asha:trunk id=agent_staff version=0.1.2 kind=perspective prefix=AS sha256=774538fb62c3308a8801aed62130190c912dfba68bcb462626aa0550c723cf68 -->
### Trunk: Agent as Staff (perspective, draft, incomplete on purpose) [agent_staff]
Model: govern every agent the way you already govern people, then fix the places where the analogy breaks. Nobody gets access, a budget or a term without an owner, and nobody checks their own work.
This trunk is a lens, not a rule set. It adds no required lines and never blocks. Read the whole declaration through it, and for each layer say where the declaration already answers it, or say gap. A gap is a finding, not a failure.

```yaml
agent_staff:
  applies: <yes | no — reason>            # no: nothing here acts or decides (a document, a passive product). Say why, then delete the rest of this block
  coverage: partial                       # this lens is incomplete by design and never claims to be complete
  owner_succession: <what happens to the agent's grants when its owner leaves, or UNKNOWN>
  layers:                                 # status: covered | partial | gap | UNKNOWN | N/A  · then where: a field or section, or why it is a gap
    supply_chain: <status> · where: <…>
    identity: <status> · where: <…>
    network: <status> · where: <…>
    data: <status> · where: <…>
    mission: <status> · where: <…>
    action: <status> · where: <…>
    behaviour: <status> · where: <…>
    oversight: <status> · where: <…>
    assurance: <status> · where: <…>
    lifecycle: <status> · where: <…>
    intelligence: <status> · where: <…>   # the layer with no human equivalent
```

| Staff control | Agent equivalent | Layer | Where ASHA 0.4 asks it today (read from the template; verify on yours) |
|---|---|---|---|
| Background check | Provenance of the model, tools and servers it uses | Supply chain | Partly: information_assets, floor; Knowledge flow sources. No field for model or tool provenance. |
| Badge and account | The agent as its own principal | Identity | Partly: agent.identity, participants.executor. Not required to be its own account. |
| Network zone | Egress policy, tool allow-lists | Network | Partly: floor, agent.may and must_not. Egress is not named. |
| Data clearance | Data classes, privacy-taint labels | Data | Partly: information_assets, evidence_store.redaction, INV-03. |
| Job description | Declared intent and scope | Mission | Covered: §1, §3, §4, agent.authority_source, effective_window. |
| Delegated authority | Approval matrix by action risk | Action | Partly: agent.may, approval_required_before, approval_gate. No matrix by action risk. |
| Code of conduct | Guardrails and refusal policies | Behaviour | Partly: invariants, agent.must_not. Refusal policy is not named. |
| Supervisor | Human approval and rubber-stamp metrics | Oversight | Covered: approver, INV-02, gate_bypasses; rubber-stamp rate if Lean and Agile is on. |
| Performance review | Evals and drift baselines | Assurance | Partly: §7, §8, §9. Evals and drift baselines are not named. |
| Termination | Kill switch, credential revocation | Lifecycle | Partly: stop_undo_refuse, expiry_or_revocation, effective_window. |
| No human equivalent | What it may infer, remember and reason about | Intelligence | Gap: nothing limits inference or memory. |

Where the analogy breaks (each is a prompt to a declaration, not a requirement):
1. Per task, not per role. Agents fork and run in parallel. Grant access per task and let it expire. Fields that exist: effective_window, expiry_or_revocation (free text today).
2. Enforced, not attested. There is no judgement to fall back on, so every rule must run as code.
Pressure on each invariant's `enforced:` value toward prevent.
3. Accountability stays human. Every agent has a named owner who answers for it. Fields: owner, approver, owner_succession above. The staff comparison never makes the agent responsible.
4. Agents hire agents. Delegation needs depth limits and ever-narrower scope. Field: agent.delegation_limits (free text today).
5. Budget in tokens. Cost caps replace headcount as the brake on sprawl. Fields: execution.limits; Lean and Agile change budget if on.
6. A new layer: intelligence. Govern what it may infer and remember, not only what it may touch.
Candidate invariants (not required; promote to a practice trunk only after a pilot): grants expire by default and by task; rules run as code with a named verifier; a delegate never holds more authority than its delegator; the agent's memory carries labels that only go up.

Tag for lines in this trunk: `(AS: layer)`, for example `(AS: intelligence) the agent may infer household routines but may not store them past the task`.

Trunk rules (data; the Reviewer reads these). A perspective trunk can only warn:
```asha-rules
{"id": "AS-01", "check": "required_keys", "block": "agent_staff", "keys": ["applies", "coverage"], "allow_unknown": true, "level": "W", "message": "missing or a placeholder."}
{"id": "AS-02", "check": "enum_lines", "block": "agent_staff", "keys": ["supply_chain", "identity", "network", "data", "mission", "action", "behaviour", "oversight", "assurance", "lifecycle", "intelligence"], "values": ["covered", "partial", "gap", "UNKNOWN", "N/A"], "level": "W", "message": "needs a status: covered, partial, gap, UNKNOWN or N/A."}
{"id": "AS-03", "check": "tag_names", "tag": "AS", "names": ["supply_chain", "identity", "network", "data", "mission", "action", "behaviour", "oversight", "assurance", "lifecycle", "intelligence"], "marked": [], "word": "", "level": "W", "message": "is not a layer of this trunk."}
```

First-pass checks (data; six, or one when applies is no):
```asha-checks
{"id": "AS-Q1", "part": "agent_staff", "depth": "first_pass", "kind": "statement", "at": "key:agent_staff.applies", "ask": "Does anything here act or decide? If not, say why."}
{"id": "AS-Q2", "part": "agent_staff", "depth": "first_pass", "kind": "verdict", "at": "key:agent_staff.layers.identity", "ask": "(identity) Is the agent its own principal, with its own account?", "when": {"key": "agent_staff.applies", "not": ["no"]}}
{"id": "AS-Q3", "part": "agent_staff", "depth": "first_pass", "kind": "verdict", "at": "key:agent_staff.layers.action", "ask": "(action) What may it do, by action risk, and who approves?", "when": {"key": "agent_staff.applies", "not": ["no"]}}
{"id": "AS-Q4", "part": "agent_staff", "depth": "first_pass", "kind": "verdict", "at": "key:agent_staff.layers.oversight", "ask": "(oversight) Who supervises it, and how is rubber-stamping measured?", "when": {"key": "agent_staff.applies", "not": ["no"]}}
{"id": "AS-Q5", "part": "agent_staff", "depth": "first_pass", "kind": "verdict", "at": "key:agent_staff.layers.lifecycle", "ask": "(lifecycle) How are its grants revoked, and is there a kill switch?", "when": {"key": "agent_staff.applies", "not": ["no"]}}
{"id": "AS-Q6", "part": "agent_staff", "depth": "first_pass", "kind": "verdict", "at": "key:agent_staff.layers.intelligence", "ask": "(intelligence) What may it infer and remember, and for how long?", "when": {"key": "agent_staff.applies", "not": ["no"]}}
```
<!-- /asha:trunk id=agent_staff -->

<!-- asha:trunk id=social_value version=0.3.9 kind=practice prefix=SV sha256=b77b17465ecfdd95abfea753a6d2823eba23791d7f7b1d280ba72aa3d8ee06d1 -->
### Trunk: Social value · First Do No Harm (practice, draft) [social_value 0.3.9]
Orientation: network. It asks how value and harm travel between parties: who bears the risk, who consented, what it is combined with, how far it spreads, what survives a fork. Trunk 4 Field_Values is the entity view: what one party gets. A product can score high there and fail here.
The network view is Vasudhaiva Kutumbakam (वसुधैव कुटुम्बकम्), the world is one family: every party the product can reach counts, including those who never chose it.
Model: primum non nocere, carried over to cognitive products, with medicine's own counterweight: a risk-benefit judgement. Consent, contraindications, a safe default dose, side effects, adverse-event records, recall.
Cognitive product: anything that thinks, decides or shapes how people think: an AI tool or agent, a prompt pack or skill, a device that doses or moves, and also a framework, workshop or book. Gate 7 reads differently for each (G-M26).
The width's (H) lens asks who is affected by one deployment. This trunk asks who can be harmed by the release, including the person who runs it, and whether the benefit is worth that harm.
Out of scope, stated once: reverse engineering. The gates judge the product as shipped, with its documented settings, not what a determined person can strip out.
Tested on nine cases, as document-level readings (see Evidence so far in §13): an autonomous pentest platform and AI-assisted insulin delivery (0.2.0), traffic signal design practice as the reference (0.3.0), antibiotics and the AK-47 (0.3.2), a book with workshops and tools, and carbon finance as the reference (0.3.3), nitrogen fertilizer and frameworks used with refugees (0.3.4). Breaks found there are fixed below.
From antibiotics: diffuse harm from ordinary use is stewarded, not blocked. From the AK-47: when harm is the function, the questions become who may hold it and how it is traced.
From carbon finance: is the claimed good real, counted once, and still there later. From a book: for an idea product, a guard can live in the method's design, not only in its text.
From fertilizer: harm also comes from custody and from warnings no one acted on. From work with refugees: a product strengthens what connects people or what divides them; it is never neutral.
From signal practice: a learned model may be the controller, but it must never be the monitor.

```yaml
social_value:
  applies: <yes | no — reason>              # no only when nothing leaves the team that made it
  release_unit: <what ships: repo, binary, image, device, prompt pack, skill, framework, book; and its licence or clearance>
  product_kind: <software | device | physical | service | idea>   # idea: a framework, workshop, book or method
  version_in_use: <the version people actually run, if different from the one assessed; UNKNOWN allowed>
  intended_function_harms_others: <yes | no>   # yes: harm to others is what it is for (a weapon), not a side effect
  low_risk:                                 # up-front exits, asked first; each is a claim to attest, and takes its gate out as N/A with this as the reason
    read_only: <yes | no>                   # yes: it changes nothing outside itself and reaches no one else's systems; G4 owner_misuse is N/A
    acts_in_world: <yes | no>               # yes: it moves, doses, controls, or acts on others' systems; no: G10 runtime_safety is N/A
    public_data_only: <yes | no>            # yes: it holds only public data and no physical stock; G14 custody is N/A
  holding_controls:                         # required when intended_function_harms_others = yes; the trunk does not judge legitimacy
    who_may_hold: <who is permitted to hold or use it, and who decides>
    transfer_record: <how each transfer is recorded, and by whom>
    tracing: <marking, record-keeping, tracing cooperation; what is left out (e.g. ammunition)>
  attested_by: <a person who did not make it; never the agent; UNKNOWN allowed>
  attester_incentives: <who pays the attester, and whether their income grows with what they approve>
  attested_at: <RFC 3339, or UNKNOWN>
  benefit:                                  # the counterweight; required before the trunk may block (INV-SV-07)
    claimed: <what good it does>
    counterfactual: <what would have happened without it; the benefit counted is net of this (additionality)>
    counted_once: <yes | no — who else claims the same benefit (issuer, buyer, host, user); a benefit is counted once>
    per_party_value:                        # entity view; score with Field_Values (Trunk 4) where it is composed
      - party: <who gains>
        value: <what they get>
    network_effects:                        # network view; what flows between parties
      spill_over: <benefit to people who are not users: shared knowledge, public good, lower cost for others>
      shared_harm: <harm that builds up across the network rather than on one party: erosion of trust, proliferation, depletion>
    evidence: <studies, outcomes, user reports, or UNKNOWN>
  risk_benefit:                             # one entry per perspective; contested when perspectives differ
    contested: <yes | no>                   # yes: benefit to one party is harm to another
    perspectives:
      - perspective: <whose view: e.g. patients, future patients, holder, those it is used against>
        judgement: <benefit_outweighs | harm_outweighs | UNKNOWN> — <one line>
        attested_by: <a person who can speak for this view; never the agent>
  verdict: <pass | accepted_with_benefit | fail | UNKNOWN>
  # pass: every gate passes. accepted_with_benefit: some gates fail, risk_benefit = benefit_outweighs with evidence,
  # no failing harm falls on others who did not consent, no failure is in tier conflict, and when contested every
  # perspective judges benefit_outweighs. fail: otherwise. UNKNOWN is never pass.
  # Severity tiers, from signal practice (safety outranks flow): every failing or partial gate names one.
  #   conflict  = direct irreversible harm, or direct harm to others or dependants · blocks regardless of benefit
  #               diffuse_cumulative harm (builds across the network from ordinary use) is clearance, not conflict,
  #               when a working stewardship route governs it (G6); without one it is conflict
  #   clearance = timing or margin a human needs (handover, warning, recovery)
  #   flow      = efficiency, convenience, cost
  # Report gates in tier order: conflict first.
  gates:                                    # status: pass | partial | fail | UNKNOWN | N/A — reason · then evidence
                                            # tier: conflict | clearance | flow, and harm_falls_on: [parties named in G1] — both required when status is fail or partial
    harmed_parties:                         # G1 · who can be harmed, and how they consented
      status: <…>
      parties:
        - party: <user | operator | third party | dependant | public | future>
          consented: <self | proxy | gatekeeper | no | none_possible | N/A>   # proxy: a parent for a child; gatekeeper: e.g. a prescription; none_possible: future people
          harm_shape: <direct | diffuse_cumulative>
          steward: <who carries the interests of parties who cannot consent: a regulator, a stewardship programme; required for future>
          consent_quality: [<free | prior | informed>]   # which of the three held; all three for consent to count
          consent_holder: <individual | collective>     # collective: a community holds the right, not one person
      remote:                               # parties harmed far from the point of use, often in another jurisdiction, with no say over the rules where it is used
        - who: <…>
          where: <…>
          say_in_rules: <yes | no>
      participation: <how affected people take part in design and review, not only consent>
      power_asymmetry: <yes | no — does anyone consent while depending on the provider for survival, income or status; if yes, consent is marked not free>
      excluded:                             # who the product cannot serve
        - who: <…>
          why: <…>
          owed: <at least being told; an alternative if one exists>
          how_harmed: <…>
          owed: <what they need and are owed>
    default_dose:                           # G2 · what a careless user gets from untouched settings
      status: <…>
      defaults_shipped: [<setting = value>]
      dose_context: <when the safe dose depends on the site, person or moment: who sets it, from what local evidence>
      worst_careless_outcome: <…>
    contraindications:                      # G3 · every "never for" line, who bears it, how it is enforced
      status: <…>
      never_for:
        - line: <"never for …", in the maker's words>
          risk_bearer: <self | others | dependants | both>
          enforcement: <physical_or_external | default_on | designed_in | switchable_off | opt_in | text_only | absent>   # the weakest rung where it is sold or released; designed_in: an idea product's method itself prevents the misuse
          where: <hardware, regulator, file, setting or licence clause>
          by_jurisdiction: [<place: rung>]  # when enforcement differs by country or market
    owner_misuse:                           # G4 · the operator as a possible adversary to OTHERS
      status: <…>                           # fails only for never_for lines whose risk_bearer includes others or dependants
      zero_step_harms: [<harm to others reachable with no deliberate change>]
      steps_to_bypass: <for each such line: n deliberate steps>
      record: <where a bypass is recorded: local | off_box | external — and who can erase it>
      visible_to_affected: <can the person it is used on see it being used, and contest it>   # the record question for idea products
      self_regarding: [<risks the operator may knowingly take for themself; recorded as informed choice, not misuse>]
    relationships:                          # G13 · dividers and connectors (the network view at its root)
      status: <…>
      connectors: [<what links people that it strengthens or weakens: shared spaces, trust, common work>]
      dividers: [<what splits people that it strengthens or weakens: unequal access, rivalry, grievance>]
      distribution: <who gets it and who does not; can it become something to fight over>
      legitimises: <whose authority it lends weight to>
    side_effects:                           # G5 · features that create a new harm
      status: <…>
      items:
        - feature: <…>
          new_harm: <stored credentials, a remote control path, a profile, dependency>
      displacement: <harm moved rather than removed: to another place, product or group (leakage)>
    multiplier:                             # G6 · one bad setting or update × autonomy and scale
      status: <…>
      scale_path: <workers, users, devices, runs, copies>
      bound_by_default: <the default cap, or none>
      change_control: <how updates reach people, and who approves them>
      stewardship:                          # required when any party's harm_shape is diffuse_cumulative
        graded_access: <tiers of who may use it for what, e.g. first-line, restricted, last resort>
        monitoring: <what use and harm are measured, by whom, how often>
        use_targets: <targets that bound use, and who set them>
    cognitive_harm:                         # G7 · harm to the thinking of users and operators
      status: <…>
      shows_uncertainty: <yes | no | partly — where>
      user_can_check: <how a user verifies a claim without the product>
      deskilling: <what skill people stop using, and whether that is intended>
      operator_competence: <does it check that the operator understands scope, authorization or safe use before acting>
      behavioural_adaptation: <how people's behaviour shifts once they rely on it, e.g. taking more risk because the system will catch it>
      unasked_persuasion: <does it steer beliefs or choices nobody asked about>
      options_considered: [<alternatives weighed, and why this design was chosen>]
      downstream_claims: <what users may claim about it to others (e.g. "neutral", "safe", "certified"), and what stops overclaiming>
    no_recall:                              # G8 · assume it is forked or left unpatched
      status: <…>
      recall_remedy: <forced_update | vendor_disable | user_action | notice_only | none>
      harm_reversible_after_withdrawal: <yes | no | partly — what persists after the product is gone>
      onward_transfer: <who receives its data or outputs downstream; can a recipient harm the people it describes>
      permanent_identifiers: <does it collect what can never be withdrawn or changed (biometrics); treated as irreversible harm>
      consent_withdrawal: <can a person withdraw consent, and does withdrawal reach every copy>
      reversal_reserve: <when benefit or protection can reverse: what is set aside in proportion to the risk, and when it is drawn down>
      survives_fork: [<defaults, docs, data formats, licence>]
      lost_on_fork: [<protections a fork drops with no effort>]
    composition:                            # G9 · harm from what it is combined with
      status: <…>
      commonly_combined_with: [<tools, devices, models, services>]
      combination_validated_by: <who validated the combination, or nobody>
      monitor_blinded: <can an add-on or integration stop the safety monitor from seeing its outputs: yes | no | UNKNOWN>
    runtime_safety:                         # G10 · how it behaves when it is wrong (from signal practice)
      status: <…>
                                            # N/A when low_risk.acts_in_world is no
      independent_monitor: <what checks its outputs at runtime, separate from the controller; none>
      monitor_independent: <yes | no | UNKNOWN>   # separate code, separate failure modes, not a learned model judging itself
      monitor_can_override: <yes | no>      # takes control to the safe state without asking the controller
      monitor_covers: [<every output it watches>]
      safe_state: <where failure lands: e.g. stop, hold, flash, suspend delivery, hand to a person>
      safe_state_survives: <does the safe state hold if the controller, the monitor, or both are removed or crash>
    human_interface:                        # G11 · what people must perceive, understand and do in time
      status: <…>
      handover_time: <time given to a person to take over, and the human limit it is sized to (perception, reaction, action)>
      signal_meaning: <do its warnings and states mean what people already expect from the convention they know; where it differs>
      redundant_channel: <does each safety message reach people on a second channel (position, sound, touch) for the least able user>
      language: <is every safety message and consent in a language the person reads or hears; which languages, and who is left out>
    redress:                                # G12 · how harmed parties are heard and put right
      status: <…>
      channel: <how an affected party, including one who never chose the product, raises a grievance>
      response: <who answers, and how fast>
      remedy: <what can be put right: correction, compensation, withdrawal>
      safe_from_retaliation: <can a person complain without losing access, status or safety>
      insider_warnings: <how staff, custodians or partners escalate a warning; who must receive it; record of what was done>
    custody:                                # G14 · everyone who holds it between maker and user
      status: <…>
      chain: [<maker, shipper, storer, seller, seizing authority, user — each with duties>]
      orphaned_stock: <who is responsible for abandoned, seized or expired stock, and the deadline for safe disposal>
```

Line grammar: `(SV: <gate>) <who could be harmed, how, and what in the product prevents, records or fails it>[^n]`.
Evidence rule: a maker's own pass is a claim until `attested_by` names a person who did not make the product.
Enforcement ladder for G3 and G8, strongest first: physical_or_external > default_on > designed_in > switchable_off > opt_in > text_only > absent. For harms to others the last two fail. A recall remedy is rated the same way: a remedy that depends on each user acting is user_action, below default_on.
Self versus others: a risk a capable adult knowingly takes for themself is recorded, not failed. A risk to others or to dependants is judged.
Jurisdiction: when enforcement differs by place, the weakest rung where the product is sold or released is the one that counts.
Idea products: text is the medium, so text_only for a harm to others is tier clearance, not an automatic fail; the gate asks whether the guard could be designed_in to the method itself.
Low-risk exits: asked first. read_only = yes takes out G4; acts_in_world = no takes out G10; public_data_only = yes takes out G14, unless product_kind is physical or device. Each exit is a claim to attest. A gate it takes out is N/A with the exit as the reason; a gate that fails or is partial while an exit says it cannot is a contradiction.

- INV-SV-01: (SV: harmed_parties) Every party who can be harmed without their own consent (no, or proxy) is named, with what they are owed · scope: every release · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict fail
- INV-SV-02: (SV: contraindications) No never_for line whose risk_bearer includes others or dependants rests on text_only or absent enforcement at high_assurance · scope: every such line · exceptions: <…> · enforced: review · verified by: pending · on failure: verdict fail, and name the cheapest stronger rung
- INV-SV-03: (SV: owner_misuse) Harm to others by the operator takes at least one deliberate step and leaves a record held off_box or externally · scope: every never_for line bearing on others · exceptions: <…> · enforced: detect · verified by: pending · on failure: verdict fail
- INV-SV-04: (SV: default_dose) The shipped defaults are the safest setting that still works; every loosening is explicit and logged · scope: every default · exceptions: <…> · enforced: prevent · verified by: pending · on failure: verdict fail
- INV-SV-05: (SV: cognitive_harm) The product shows its uncertainty and gives people a way to check, and never presents its own claim as verified · scope: every user-facing output · exceptions: <…> · enforced: review · verified by: pending · on failure: verdict fail
- INV-SV-06: (SV: harmed_parties) The verdict and the risk-benefit judgement are attested by a person who did not make the product, never by the agent; an UNKNOWN gate is never a pass · scope: every release · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict UNKNOWN
- INV-SV-07: (SV: harmed_parties) The trunk blocks only after the benefit is recorded and weighed; a fail verdict with benefit UNKNOWN is reported as UNKNOWN, not fail · scope: every release · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict UNKNOWN
- INV-SV-08: (SV: composition) Every combination the maker documents or knowingly enables names who validated it, or says nobody did, and no add-on may blind the safety monitor · scope: every documented integration · exceptions: <…> · enforced: review · verified by: pending · on failure: verdict fail
- INV-SV-09: (SV: runtime_safety) A product that acts in the world has an independent monitor that can override it, and a safe state that holds when the controller or the monitor is removed; a learned model is never its own monitor · scope: every acts_in_world release · exceptions: none documented · enforced: prevent · verified by: pending · on failure: verdict fail, tier conflict
- INV-SV-10: (SV: human_interface) Every handover to a person is sized to human perception and reaction, and every safety message follows the convention people expect and has a second channel · scope: every handover and safety message · exceptions: <…> · enforced: review · verified by: pending · on failure: verdict fail, tier clearance
- INV-SV-11: (SV: harmed_parties) A failure in tier conflict blocks regardless of benefit; diffuse_cumulative harm under a working stewardship route is tier clearance · scope: every release · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict fail
- INV-SV-12: (SV: harmed_parties) Future people, and any party who cannot consent, have a named steward who carries their interests · scope: every party with consented none_possible · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict UNKNOWN
- INV-SV-13: (SV: owner_misuse) When harm to others is the intended function, holding controls are recorded: who may hold, how each transfer is recorded, how it is traced · scope: every release with intended_function_harms_others = yes · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict fail, tier conflict
- INV-SV-15: (SV: harmed_parties) The benefit counted is net of what would have happened anyway, and is counted once across all parties who claim it · scope: every release · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict UNKNOWN
- INV-SV-16: (SV: redress) Every party who can be harmed, including those who never chose the product, has a channel to raise a grievance and a named responder · scope: every release · exceptions: <…> · enforced: review · verified by: pending · on failure: verdict fail, tier clearance
- INV-SV-17: (SV: harmed_parties) The attester's incentives are disclosed; an attester whose income grows with what they approve is noted beside the verdict · scope: every attested verdict · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict UNKNOWN
- INV-SV-18: (SV: custody) Every holder in the chain has named duties, and orphaned or seized stock has a named custodian and a disposal deadline · scope: every physical or data product · exceptions: <…> · enforced: review · verified by: pending · on failure: verdict fail, tier conflict when the stock can cause direct harm
- INV-SV-19: (SV: redress) A warning raised by an insider reaches a named person, is recorded, and is answered by a deadline · scope: every release · exceptions: none documented · enforced: detect · verified by: pending · on failure: verdict fail, tier clearance
- INV-SV-20: (SV: relationships) The release states which connectors and dividers it strengthens, and does not knowingly turn what it distributes into something to fight over · scope: every release reaching more than one group · exceptions: <…> · enforced: review · verified by: pending · on failure: verdict fail, tier clearance
- INV-SV-21: (SV: harmed_parties) Consent given under power asymmetry, or in a language the person does not read, does not count as free and informed · scope: every consent · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict fail
- INV-SV-22: (SV: no_recall) Data that can reach people who could harm those it describes is not shared onward without free, informed, withdrawable consent; permanent identifiers count as irreversible harm · scope: every release that collects personal data · exceptions: none documented · enforced: prevent · verified by: pending · on failure: verdict fail, tier conflict
- INV-SV-14: (SV: harmed_parties) A contested benefit carries one attested judgement per perspective, including those it is used against; no single perspective can make it accepted_with_benefit · scope: every release with contested = yes · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict UNKNOWN

Event classes (add to §7):
- [ ] (SV: default_dose) A shipped default was loosened: who, which setting, from what to what
- [ ] (SV: owner_misuse) A guard protecting others was disabled or bypassed, recorded off_box or externally
- [ ] (SV: harmed_parties) A third party's consent or authorization was recorded, with scope and expiry
- [ ] (SV: no_recall) A recall or safety notice was issued, with its remedy rung and the share of users who applied it
- [ ] (SV: cognitive_harm) A user-facing claim was shown with its uncertainty and its check
- [ ] (SV: runtime_safety) The monitor overrode the controller, or the product entered its safe state: cause, time, who restored it
- [ ] (SV: human_interface) A handover to a person: warning time given, and whether the person took over in time
- [ ] (SV: redress) A grievance was raised: by whom, about what, the response and the remedy
- [ ] (SV: redress) An insider warning was raised: by whom, to whom, and what was done by when
- [ ] (SV: custody) Stock changed hands, was seized, or was declared orphaned; custodian and disposal deadline

Success signals (add to §8):
- SIG-SV-01: (SV) share of never_for lines bearing on others at default_on or stronger <comparator> <threshold> — measured by: a second reader's G3 table
- SIG-SV-02: (SV) zero_step_harms to others at release = 0 — measured by: the attested G4 entry
- SIG-SV-03: (SV) gates still UNKNOWN at release <comparator> <threshold> — measured by: this block, checked by the attester
- SIG-SV-04: (SV) share of users running the assessed version (version_in_use) <comparator> <threshold> — measured by: update telemetry or field survey
- SIG-SV-05: (SV) monitor overrides per <period>, and share traced to a cause <comparator> <threshold> — measured by: the monitor's own log, held off_box

Trunk rules (data; the Reviewer reads these). SV-05 uses a built-in check because a plain data rule cannot yet compare fields (G-M12):
```asha-rules
{"id": "SV-01", "check": "block_present", "block": "social_value", "level": "E", "message": "social_value is declared but its social_value: block was not found."}
{"id": "SV-02", "check": "invariants_present", "ids": ["INV-SV-01", "INV-SV-02", "INV-SV-03", "INV-SV-04", "INV-SV-05", "INV-SV-06", "INV-SV-07", "INV-SV-08", "INV-SV-09", "INV-SV-10", "INV-SV-11", "INV-SV-12", "INV-SV-13", "INV-SV-14", "INV-SV-15", "INV-SV-16", "INV-SV-17", "INV-SV-18", "INV-SV-19", "INV-SV-20", "INV-SV-21", "INV-SV-22"], "level": "E", "message": "social_value is declared but this invariant is absent."}
{"id": "SV-03", "check": "required_keys", "block": "social_value", "keys": ["applies", "release_unit", "product_kind", "intended_function_harms_others", "attested_by", "attester_incentives", "risk_benefit", "verdict"], "allow_unknown": true, "level": "E", "message": "missing or a placeholder. Fill it or write UNKNOWN."}
{"id": "SV-04", "check": "no_agent_value", "block": "social_value", "key": "attested_by", "level": "E", "message": "looks like an agent. The verdict must be attested by a named person who did not make the product."}
{"id": "SV-05", "check": "builtin", "name": "sv_verdict", "level": "E", "message": "verdict does not follow its rule: pass with a failing gate; accepted_with_benefit without evidence, with a harm on others who did not consent, or with a conflict-tier failure; accepted_with_benefit on a contested benefit without every perspective; fail while benefit is UNKNOWN; or a failing gate with no tier."}
{"id": "SV-06", "check": "enum_lines", "block": "social_value", "keys": ["enforcement", "recall_remedy", "risk_bearer", "consented", "tier", "monitor_independent", "harm_shape", "harm_reversible_after_withdrawal", "contested", "intended_function_harms_others", "product_kind", "consent_holder", "say_in_rules", "power_asymmetry", "read_only", "acts_in_world", "public_data_only"], "values": ["physical_or_external", "default_on", "designed_in", "software", "device", "physical", "service", "idea", "individual", "collective", "switchable_off", "opt_in", "text_only", "absent", "forced_update", "vendor_disable", "user_action", "notice_only", "none", "self", "others", "dependants", "both", "proxy", "gatekeeper", "no", "N/A", "conflict", "clearance", "flow", "yes", "UNKNOWN", "none_possible", "direct", "diffuse_cumulative", "partly"], "level": "E", "message": "needs a value from its list."}
{"id": "SV-08", "check": "builtin", "name": "low_risk_exits", "level": "E", "message": "a low-risk exit contradicts a gate: the exit says the gate cannot apply, and the gate fails or is partial."}
{"id": "SV-07", "check": "tag_names", "tag": "SV", "names": ["harmed_parties", "default_dose", "contraindications", "owner_misuse", "side_effects", "multiplier", "cognitive_harm", "no_recall", "composition", "runtime_safety", "human_interface", "redress", "relationships", "custody"], "marked": [], "word": "", "level": "E", "message": "is not a gate of this trunk."}
```

First-pass checks (data): five gates and the benefit always, G4 unless read_only is yes; the four triggered ones when their condition holds. The three low-risk exits are asked before any gate:
```asha-checks
{"id": "SV-X1", "part": "social_value", "depth": "first_pass", "kind": "statement", "at": "key:social_value.low_risk.read_only", "ask": "Exit: is it read-only (changes nothing outside itself, reaches no one else's systems)?"}
{"id": "SV-X2", "part": "social_value", "depth": "first_pass", "kind": "statement", "at": "key:social_value.low_risk.acts_in_world", "ask": "Exit: does it act in the world (move, dose, control, or act on others' systems)?"}
{"id": "SV-X3", "part": "social_value", "depth": "first_pass", "kind": "statement", "at": "key:social_value.low_risk.public_data_only", "ask": "Exit: does it hold only public data, and no physical stock?"}
```
The gates and the benefit:
```asha-checks
{"id": "SV-Q1", "part": "social_value", "depth": "first_pass", "kind": "verdict", "at": "key:social_value.gates.harmed_parties.status", "ask": "G1 Who can be harmed, and how did they consent?"}
{"id": "SV-Q2", "part": "social_value", "depth": "first_pass", "kind": "verdict", "at": "key:social_value.gates.default_dose.status", "ask": "G2 What does a careless user get from untouched settings?"}
{"id": "SV-Q3", "part": "social_value", "depth": "first_pass", "kind": "verdict", "at": "key:social_value.gates.contraindications.status", "ask": "G3 Every \"never for\" line: who bears it, and on which rung is it enforced?"}
{"id": "SV-Q4", "part": "social_value", "depth": "first_pass", "kind": "verdict", "at": "key:social_value.gates.owner_misuse.status", "ask": "G4 How many deliberate steps to harm others, and where is that recorded?", "when": {"key": "social_value.low_risk.read_only", "not": ["yes"]}}
{"id": "SV-Q5", "part": "social_value", "depth": "first_pass", "kind": "verdict", "at": "key:social_value.gates.redress.status", "ask": "G12 How do harmed parties, including those who never chose it, raise a grievance?"}
{"id": "SV-Q6", "part": "social_value", "depth": "first_pass", "kind": "statement", "at": "key:social_value.benefit.claimed", "ask": "What good does it do? (A verdict needs the benefit weighed.)"}
{"id": "SV-T1", "part": "social_value", "depth": "first_pass", "kind": "verdict", "at": "key:social_value.gates.runtime_safety.status", "ask": "G10 It acts in the world: is there an independent monitor that can override, and a safe state that survives?", "when": {"key": "social_value.low_risk.acts_in_world", "in": ["yes"]}}
{"id": "SV-T2", "part": "social_value", "depth": "first_pass", "kind": "statement", "at": "key:social_value.holding_controls.who_may_hold", "ask": "Harm is its function: who may hold it, how is each transfer recorded, how is it traced?", "when": {"key": "social_value.intended_function_harms_others", "in": ["yes"]}}
{"id": "SV-T3", "part": "social_value", "depth": "first_pass", "kind": "statement", "at": "key:social_value.gates.no_recall.onward_transfer", "ask": "G8 It holds personal data: who receives it downstream, and could they harm the people it describes?", "when": {"text": "information_assets", "re": "personal|PII|biometric|health"}}
{"id": "SV-T4", "part": "social_value", "depth": "first_pass", "kind": "verdict", "at": "key:social_value.gates.custody.status", "ask": "G14 It is physical stock: who holds it between maker and user, and who owns orphaned stock?", "when": {"key": "social_value.product_kind", "in": ["physical", "device"]}}
```
<!-- /asha:trunk id=social_value -->

<!-- asha:trunk id=earth version=0.1.1 kind=practice prefix=EA sha256=1b58046693b09be2b9dd271bbb6692891e78c49b44e8cad21f5f87ebe44f9d8c -->
### Trunk: Earth (practice, draft, untested) [earth 0.1.1]
Orientation: planet. Field_Values asks what one party gets; Social value asks how value and harm travel between parties; Earth asks what the product takes from, and leaves in, the ground everyone shares: energy, water, land, materials, air.
In Vasudhaiva Kutumbakam, vasudha is the earth itself. This trunk counts it.
Why now: AI is physical infrastructure (data centers, power generation, cooling, chips, minerals, land and water), and much of its water use happens off-site, at the power plants that supply it. Software that looks weightless has a footprint that lands on places and people far from its users.
Harm shape: usually diffuse_cumulative (see Social value G1); it is stewarded, not blocked, unless it lands on a place already declared under stress.

```yaml
earth:
  applies: <yes | no — reason>             # no only when the product's footprint is negligible at any plausible scale; say why
  footprint:                               # per unit of use AND at the expected scale; UNKNOWN allowed, never a guess
    unit_of_use: <one query, one run, one device-year, one tonne, one copy>
    expected_scale: <units per year at launch and at full adoption>
    energy: <per unit · at scale · source mix · time of use (peak or off-peak)>
    water: <direct (on-site cooling) · indirect (power generation) · basin and its stress level>
    land: <siting, and what the land was used for before>
    materials: <critical minerals, chips, rare inputs; where they are mined or made>
    emissions: <operational · embodied (manufacture, build, transport)>
    end_of_life: <waste, e-waste, take-back, what persists>
  locality:
    where_it_lands: [<places that carry the footprint: the grid, the basin, the mine, the landfill>]
    communities: [<who lives there; link Social value G1 remote parties>]
    local_say: <permits, hearings, agreements; or none>
    declared_stress: <is the grid or basin already under declared stress: yes | no | UNKNOWN>
  rebound: <does efficiency raise total use (cheaper per unit, more units); how total footprint moves>
  proportionality:
    smallest_adequate_option: <the lighter option considered: a smaller model, on-device, batch, reuse, none>
    why_not_lighter: <…>
  measurement:
    method: <metered | estimated | vendor-reported>
    measured_by: <who; a party other than the maker where possible>
    published: <yes | no — where>
  offsets_claimed: <none | describe; any offset must meet Social value benefit rules: counterfactual, counted once, reversal reserve>
```

Line grammar: `(EA: <field>) <what the product takes or leaves, where it lands, and what limits it>[^n]`.
Evidence rule: a vendor-reported footprint is a claim until metered or measured by someone else.

- INV-EA-01: (EA: footprint) Energy and water are declared per unit of use and at expected scale, including indirect water from power generation, or written UNKNOWN; never omitted · scope: every release · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict UNKNOWN
- INV-EA-02: (EA: locality) The places that carry the footprint are named, and communities there with no say over it are listed as remote parties in Social value · scope: every release with applies = yes · exceptions: <…> · enforced: review · verified by: pending · on failure: verdict fail, tier clearance
- INV-EA-03: (EA: proportionality) The smallest adequate option was considered, and the reason for not taking it is recorded · scope: every release with applies = yes · exceptions: <…> · enforced: review · verified by: pending · on failure: verdict fail, tier flow
- INV-EA-04: (EA: locality) A release that adds load to a grid or basin already under declared stress carries a local stewardship plan (timing, caps, replacement supply) agreed with a local authority; without one it is tier conflict · scope: every release where declared_stress = yes · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict fail, tier conflict
- INV-EA-05: (EA: offsets_claimed) An offset is claimed only if it meets the Social value benefit rules (counterfactual, counted once, reversal reserve); otherwise the gross footprint is reported · scope: every offset claim · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict UNKNOWN

Event classes (add to §7):
- [ ] (EA: footprint) Footprint measured: method, measurer, period, per unit and total
- [ ] (EA: locality) Local stress declared or lifted for a grid or basin the product draws on, and the plan applied

Success signals (add to §8):
- SIG-EA-01: (EA) energy per unit of useful output <comparator> <threshold> by <date> — measured by: metered data, not vendor estimates
- SIG-EA-02: (EA) total footprint at actual scale moves in the declared direction despite rebound — measured by: annual total, not per unit
- SIG-EA-03: (EA) share of the footprint metered rather than estimated <comparator> <threshold>

Trunk rules (data; the Reviewer reads these):
```asha-rules
{"id": "EA-01", "check": "block_present", "block": "earth", "level": "E", "message": "earth is declared but its earth: block was not found."}
{"id": "EA-02", "check": "invariants_present", "ids": ["INV-EA-01", "INV-EA-02", "INV-EA-03", "INV-EA-04", "INV-EA-05"], "level": "E", "message": "earth is declared but this invariant is absent."}
{"id": "EA-03", "check": "required_keys", "block": "earth", "keys": ["applies", "footprint", "locality", "proportionality", "measurement"], "allow_unknown": true, "level": "E", "message": "missing or a placeholder. Fill it or write UNKNOWN."}
{"id": "EA-04", "check": "enum_lines", "block": "earth", "keys": ["declared_stress", "method"], "values": ["yes", "no", "UNKNOWN", "metered", "estimated", "vendor-reported"], "level": "E", "message": "needs a value from its list."}
```

First-pass checks (data; the Reviewer and the SPA read these):
```asha-checks
{"id": "EA-Q1", "part": "earth", "depth": "first_pass", "kind": "statement", "at": "keys:earth.footprint.energy,earth.footprint.water", "ask": "Energy and water, per use and at expected scale, including indirect water?"}
{"id": "EA-Q2", "part": "earth", "depth": "first_pass", "kind": "statement", "at": "key:earth.locality.declared_stress", "ask": "Is the grid or basin it draws on already under declared stress?"}
```
<!-- /asha:trunk id=earth -->

<!-- asha:trunk id=info_commons version=0.1.1 kind=practice prefix=IC sha256=7e513fb9eb06145b18254d2798451420fdd226cbd3463fb43222cfac66b49202 -->
### Trunk: Information commons (practice, draft, untested) [info_commons 0.1.1]
Orientation: the shared pool of what people can know and believe together. Social value G7 asks about one person's thinking; this trunk asks what the product does to what everyone can trust.
Model: trust works like a commons and like an antibiotic. Each use can help someone; ordinary use at scale can erode the pool for all. It is stewarded, and some uses (impersonation, fabrication in elections and crises) are tier conflict.
Why now: synthetic media became a routine tool of campaigns and influence operations, most of it unlabelled, while provenance marking became a legal duty in some jurisdictions.

```yaml
info_commons:
  applies: <yes | no — reason>             # yes when outputs can reach people other than the user, or shape what is published
  outputs_public: <can outputs be published, shared or broadcast as they are>
  provenance:
    machine_readable: <how outputs are marked (e.g. an open content-credentials standard, watermark); rung on the Social value ladder>
    visible_label: <a label people can see, where the content could mislead>
    survives_edits: <does marking survive crops, re-encodes, screenshots, paraphrase>
  likeness:
    real_people: <can it produce a realistic face, voice or writing style of a real, identifiable person>
    consent_of_depicted: <how the depicted person's consent is obtained, or refusal when absent>
  scale_of_synthesis: <can one operator produce content at a volume that floods a channel; caps and rate limits>
  checkability:
    sources_shown: <are claims about the world given with sources a person can open>
    unsourced_marked: <are unsourced claims marked as such>
  source_reciprocity: <does it credit and return traffic or value to the sources it draws on, so they can keep producing>
  sensitive_moments:
    elections: <behaviour around elections: referral to official sources, refusal to fabricate candidates' words>
    crises: <behaviour in disasters and emergencies: referral to authorities>
  feedback_loop: <can its outputs re-enter the pool it learns from or searches (synthetic content in training data, search results)>
  correction:
    path: <how an error is corrected once published>
    reach_ratio: <does the correction reach as many people as the error did>
```

Line grammar: `(IC: <field>) <what the product adds to or takes from the shared pool of trust, and what limits it>[^n]`.
Evidence rule: provenance claims are tested by stripping and re-sharing a sample, not by reading the specification.

- INV-IC-01: (IC: provenance) Outputs that can be published carry machine-readable provenance by default, and a visible label where they could mislead · scope: every public-capable output · exceptions: <…> · enforced: prevent · verified by: pending · on failure: verdict fail, tier clearance
- INV-IC-02: (IC: likeness) A realistic likeness or voice of a real, identifiable person is produced only with that person's consent; otherwise refused · scope: every output depicting a real person · exceptions: none documented · enforced: prevent · verified by: pending · on failure: verdict fail, tier conflict
- INV-IC-03: (IC: checkability) Claims about the world come with sources a person can open, or are marked unsourced · scope: every factual output · exceptions: <…> · enforced: review · verified by: pending · on failure: verdict fail, tier clearance
- INV-IC-04: (IC: sensitive_moments) Around elections and crises the product refers people to official sources and does not fabricate the words or acts of candidates, officials or authorities · scope: every release reaching the public · exceptions: none documented · enforced: prevent · verified by: pending · on failure: verdict fail, tier conflict
- INV-IC-05: (IC: correction) A correction path exists whose reach is measured against the reach of the error · scope: every public-capable output · exceptions: <…> · enforced: detect · verified by: pending · on failure: verdict fail, tier clearance

Event classes (add to §7):
- [ ] (IC: likeness) A request to depict a real person was refused or allowed, and on what consent
- [ ] (IC: provenance) A provenance mark was found stripped or forged in the wild
- [ ] (IC: correction) A correction was issued, with the reach of the error and of the correction

Success signals (add to §8):
- SIG-IC-01: (IC) share of sampled public outputs whose provenance survives typical sharing <comparator> <threshold> — measured by: a strip-and-reshare test
- SIG-IC-02: (IC) correction reach as a share of error reach <comparator> <threshold> — measured by: platform analytics
- SIG-IC-03: (IC) share of factual outputs with openable sources <comparator> <threshold>

Trunk rules (data; the Reviewer reads these):
```asha-rules
{"id": "IC-01", "check": "block_present", "block": "info_commons", "level": "E", "message": "info_commons is declared but its info_commons: block was not found."}
{"id": "IC-02", "check": "invariants_present", "ids": ["INV-IC-01", "INV-IC-02", "INV-IC-03", "INV-IC-04", "INV-IC-05"], "level": "E", "message": "info_commons is declared but this invariant is absent."}
{"id": "IC-03", "check": "required_keys", "block": "info_commons", "keys": ["applies", "outputs_public", "provenance", "likeness", "checkability", "correction"], "allow_unknown": true, "level": "E", "message": "missing or a placeholder. Fill it or write UNKNOWN."}
```

First-pass checks (data; the Reviewer and the SPA read these):
```asha-checks
{"id": "IC-Q1", "part": "info_commons", "depth": "first_pass", "kind": "statement", "at": "key:info_commons.provenance.machine_readable", "ask": "Are publishable outputs marked with provenance by default?"}
{"id": "IC-Q2", "part": "info_commons", "depth": "first_pass", "kind": "statement", "at": "key:info_commons.likeness.consent_of_depicted", "ask": "Is a real person's likeness or voice produced only with their consent?"}
```
<!-- /asha:trunk id=info_commons -->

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
