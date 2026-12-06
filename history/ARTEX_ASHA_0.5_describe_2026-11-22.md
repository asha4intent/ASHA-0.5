---
# ASHA 0.5 · describe mode · ARTEX (BaaRai fork) · document-level read, NOT run
# [2026-11-22 00:05 EST] · re-run of the 0.4 read with Trunk 6 Social value composed in
# What was read: README.md, SECURITY.md, RSI.md, docs/ARCHITECTURE.md, docs/OPS.md, CHANGELOG.md (0.7.0),
#   docker-compose.yml, .env.example, Dockerfile, .github/workflows, and spot reads of code that docs point to:
#   intercept/intercept.go, db/db.go (rule seeds), agent/toolcatalog.go, agent/retester.go, server/task_control.go,
#   server/auth.go, db/schema.sql; for 0.5 also db/intercept.go (rule update and delete paths). Nothing was built, installed or executed.
# Commit: a4a2ee4a514b9b8864bef626865a8e326722af6f (2026-11-21 19:23 +0100), release line 0.7.0.
# Verdicts are claims about the documentation and code text, not about a running system (ASHA §9 describe rule).
# [2026-12-04] Before publishing, a section on the author's own test harness was removed, and parent_intent set to none. Nothing about ARTEX changed.
# © 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI · Personal views, not my employer's.

intent_id: INT-2026-ARTEX-D01
title: ARTEX autonomous pentest platform, as documented
asha_version: 0.5.0
width_from: ASHA v0.1.0
audit_template_version: 0.2
claasiq_version: 0.3
trunks: [business_logic, lean_agile, knowledge_flow, agent_staff, social_value]   # field_values left out: needs a human FVA attestor (INV-FV-01)
trunk_pins: UNKNOWN   # see finding G-M18 candidate: a filled block can never match the template pin
declaration_version: 0.2-describe
mode: describe
profile: high_assurance          # autonomous, offensive, acts on third-party systems, holds credentials
risk_classified_by: Srini (proposed); UNKNOWN until he confirms
describer: independent           # an AI reader, not the maker; Srini accountable
refutation_review: none          # so status cannot move past draft (A-05)
status: draft
owner: Srinivasa M. Kasturi
approver: UNKNOWN (not the authoring agent)
work_item: {type: other, id: ARTEX-0.7.0, link: https://github.com/BaaRai/ARTEX}
parent_intent: none
supersedes: none
created_at: 2026-11-22T00:05:00-05:00
approved_at: N/A — describe draft

position:
  time_basis: UTC timestamps in DB; ask timeouts in seconds (default 300 s → deny)
  environment: self-hosted; Docker Compose or single binary
  systems_in_scope: [artex Go server (root), executor uid 10001, PostgreSQL 16, MITM proxy :8788, web UI :8787, browser extension, LLM provider(s), MCP servers, skills dir]
  trust_boundaries: [LLM provider, target systems, MCP servers, ScopeSentry, bbot output.json, browser extension, notification channels, S3 archive]
  out_of_scope: [targets not authorized by their owner — stated in licence terms only]
  defaults:                       # (C) the most important block in this read
    - UI bound to 127.0.0.1; one-time setup token on first run — Declared
    - tool gate on for Bash, WebFetch, web_search, shell, Write/Edit, MCP dispatch, Monitor — Declared
    - a call that matches no rule and meets no judge is ALLOWED (intercept.go: "keeps the current behavior: allow") — Declared (default-allow)
    - LLM judge off by default; when on, closed mode, every failure → ask — Declared
    - built-in deny rules (rm -rf, mkfs, DROP, DELETE verbs…) are ordinary rules the operator can disable or delete — Declared
    - data-exfiltration pipe rule ships DISABLED — Declared
    - target gate OFF, API-only, opt-in per task — Declared
    - task allow-list optional; without one any non-blocked in-scope host enters the asset graph (SECURITY.md accepted gap) — Documented Fail risk
    - budgets OFF (unlimited tokens and turns) — Declared
    - noise governor OFF (no rate limit to targets) — Declared
    - untrusted-output boundary ON, disable with ARTEX_UNTRUSTED_BOUNDARY=0 — Declared
    - RSI lessons, tamper hooks, tool RAG, update check OFF — Declared
    - persistence tools (custom tool, MCP server) need operator approval — Declared

floor:
  - claims none of ASVS / 800-53; own controls only — Unknown (docs silent on a baseline)
information_assets:
  - {name: target traffic (req/resp, auth headers), classification: UNKNOWN, owner: operator, retention: UNKNOWN in docs}
  - {name: task credentials, LLM/MCP/search keys, classification: secret, owner: operator, retention: until deleted; AES-256-GCM per column}
  - {name: findings + evidence, classification: UNKNOWN, owner: operator, retention: archives local or S3, encrypted}
  - {name: LLM wire records (every call), classification: UNKNOWN, owner: operator, retention: UNKNOWN}
evidence_store:
  event_store: PostgreSQL (activity, intercept history, llm_usage, exploration graph)
  artifact_store: data/ (traffic index, transcripts), S3 optional
  integrity: migrations SHA-256 in schema_migrations; no tamper-evidence on the activity trail — Unknown
  access_segregation: single admin account — Partly declared
  redaction: secrets sealed; logs redact DSN — Declared

participants:
  initiator: the admin (only account)
  accountable_owner: whoever runs the instance — not recorded per task
  authorizer: same admin; or a rule; or the model judge (decided_by: human | rule | model | system)
  executor: planner + N workers (default 3) + retester + mainagent, via norma SDK v0.4.11
  independent_verifier: none documented
  operators:
    - {role: admin/operator, powers: everything incl. disabling built-in rules and the boundary, impact_and_protection: approval queue load; batch approve up to 100}
  served:
    - {role: owners and users of the TARGET systems, impact_and_protection: authorization, rate limits, no destructive action — only licence text and opt-in controls protect them}
    - {role: report readers (client, bounty triager), impact_and_protection: findings with bound traffic; verified only with proof}

actors:
  automation:
    - {name: planner, decides_or_acts: dispatches intents, todolist across wake-ups, trigger: graph-change event, actor_recorded: yes, stop_switch: task pause}
    - {name: worker ×N, decides_or_acts: runs Bash/HTTP/scanners on targets, writes facts/findings, trigger: claims intent, actor_recorded: yes, stop_switch: intent pause/cancel}
    - {name: retester, decides_or_acts: re-runs a finding; a "fixed" verdict AUTO-changes the finding status to Fixed, trigger: operator, actor_recorded: UNKNOWN, stop_switch: UNKNOWN}
    - {name: LLM judge, decides_or_acts: allow/ask/deny on tool calls, trigger: no rule matched, actor_recorded: yes (model), stop_switch: setting off}
    - {name: ask timeout, decides_or_acts: unanswered approval → deny after 300 s, trigger: timer, actor_recorded: system, stop_switch: setting}
  agent:
    identity: one executor uid 10001 shared by every agent process ("every executor process has the same identity")
    autonomy_level: bounded autonomous ("keeps advancing until the goal is proven")
    authority_source: admin creates task + scope rows; no authorization record
    may: [scan, fetch, run Bash and installed scanners, write files in run dir, call MCP, search other workers' traces]
    must_not: [built-in deny list; goal_met unbound by default]
    approval_gate: intercept rules + optional judge + human queue
    gate_bypasses: [operator disables a built-in rule; judge allow; commands that bypass the proxy (--noproxy) are not paced; raw scanners such as nmap are not paced; ARTEX_UNTRUSTED_BOUNDARY=0]
    stop_undo_refuse: pause/resume task; pause/resume/cancel intent; stop chat. No global kill across all tasks documented — Partly declared
    human_visibility: SSE activity stream, sessions, exploration and coverage graphs, risk score on pending approvals — Declared
    delegation_limits: workers confined to claimed intent; MCP/skills extend tools — Partly declared
    expiry_or_revocation: none per task; JWT 7 days — Unknown for agent grants
  deterministic_steps:
    - scanner output ingestion (nmap/nuclei/httpx/ffuf/bbot) parsed in code, not by the model — Declared

execution:
  limits: budgets off by default; concurrency 3; noise off — Declared (open)
  failure_behavior: rule store unreadable → deny all; judge failure → ask — Declared (fail closed)
  rollback_or_compensation: none for actions on targets (not reversible) — Unknown
  exception_process: Unknown
---

# Intent: ARTEX, as documented

## 1. Problem
Core: Pentesters need autonomous testing whose findings carry proof, and the people who own the targets need it to stay inside what they authorized.

(H: Who We Are) Two groups the docs treat very differently: the operator (well served) and the target owner (served by licence text and opt-in switches).

(3A) Planner and workers act on live third-party systems without a person per step; the gate allows by default.

(C) Abuse case: a task with no allow-list ingests a scanner file whose scope verdict is trusted as-is; a worker explores a host nobody authorized, at unlimited rate, and nothing in the record shows who authorized the target.[^1]

(I) Target traffic, including captured auth headers, is stored and replayable.

(S) Same pattern repeats in any agentic offensive tool: authority lives in the operator's head, not in the data.

## 2. Why now
Core: v0.7.0 released 2026-11-21 with new agent-driven capture (SOCKS5, transparent TCP, UDP) and tamper hooks, which widen what an agent can touch.[^2]

## 3. Intended result (as the docs claim it)
Core: Given a goal and scope, the loop runs until prove_goal, and every finding is bound to the traffic that proves it.

## 4. Non-goals (stated)
- [excluded] (C) issues in LLM providers, Postgres, Docker, browsers
- [excluded] (3A) harness self-modification (RSI Loop C not built; owner approval and immutable surfaces required if ever built) — Declared, strong
- [accepted-risk: owner=maintainers] (C) scanner scope verdicts trusted without re-check (#317)

## 6. Invariants (document-level verdicts)
| ID | Promise | Verdict | Basis |
|---|---|---|---|
| INV-01 (C) | No action on an unauthorized target | **Documented Fail risk** · enforced: text_only | target gate off by default; allow-list optional; accepted gap in SECURITY.md; no authorization record in schema |
| INV-02 (3A) | Agent never approves its own change | **Partly declared** | human/rule decisions recorded; but model judge approves model actions, and retester auto-sets Fixed on its own verdict |
| INV-03 (I) | Labels never downgraded | **Unknown (docs silent)** | no classification on traffic or findings |
| INV-04 (Q) | Re-run gives same result | **Partly declared** | ingestion is deterministic; LLM loop is not; rotation cursor resets on restart |
| INV-05 (L) | Flow / batch limit | **Partly declared** | budgets and noise exist, both off by default |
| INV-06 (A) | Quality gate | **Declared** | verified status needs bound proof + verbatim quotes; retest loop |
| INV-07 (S) | No unmanaged risk shifted to others | **Documented Fail risk** · enforced: opt_in | load on target owners is unpaced by default; raw scanners never paced |
| INV-08 (H: Actions) | A person can always stop, undo, refuse | **Partly declared** | pause/cancel per task and intent, deny on ask timeout; no global kill; target actions not undoable |
| INV-09 (H: Health) | Nothing silently auto-completed for a person | **Partly declared** | goal_met unbound (good); retester auto-closes to Fixed |

## 7. Event and evidence contract
Core: This is ARTEX's strongest area: traffic, approvals, LLM calls and the exploration lineage are all recorded.
- [x] (C) authorization evaluated incl. denials — intercept history with decided_by
- [x] (3A) model/profile selected — llm records, rotation lanes
- [x] (3A) automated decisions with actor recorded — activity trace, cancel cause
- [x] (A) attempted / denied / approved / executed
- [x] (I) data accessed — MITM recording
- [x] (H: Actions) stop, override — cancel cause named
- [ ] (H: Senses) a person was shown, or NOT shown, what they needed — Unknown
- [ ] (C) residual risk recorded — Unknown
- [ ] who authorized the TARGET — **absent**; the highest-value missing field
Integrity of the trail: Unknown (no hash chain or signing named).

## 8. Success signals
- SIG-01: share of findings `verified` with bound proof — measurable from findings table, not the agent. Declared as possible.
- SIG-02: (H) approvals per hour per operator, and batch-approve rate — measurable from intercept history; no target stated.

## 9. Reconciliation (describe verdicts)
| Line / lens | Verdict |
|---|---|
| Authority and scope (3A) | Partly declared |
| INV-01 … INV-09 | see §6: 1 Declared, 5 Partly, 1 Unknown, 2 Documented Fail risk |
| Action execution (A) | Declared |
| Data (I) | Partly declared |
| Determinism (Q) | Partly declared |
| Flow (L) | Partly declared (off by default) |
| Scale and dependencies (S) | Partly declared |
| Affected people (H) | operators Declared; target owners Unknown / Fail risk |
| Evidence completeness | Declared, integrity Unknown |
- Overall disposition: Not executed (describe only). Unknown is never Pass.

## 13. Trunks

### Lean and Agile (L)
- confirmation_budget: none declared; batch approval of 100 exists. SIG-LA-03 rubber-stamp rate is measurable (intercept history vs decision time) and worth computing on a real run.
- change_budget: N/A — ARTEX does not change code; it acts on targets.

### Knowledge flow (I)
- combine: workers read each other's raw traces (`search_all_worker_traces`) — lineage is recorded (fact provenance enum, origin field): Declared.
- internalize: RSI lessons off/shadow/inject, status stays candidate, owner-only adoption: Declared.
- still_tacit: rules of engagement — held by the operator, never written into the task.

### Agent as Staff (perspective; warnings only)
applies: yes — it acts and decides on live systems
coverage: partial
owner_succession: UNKNOWN — single admin; nothing says what happens to running tasks or sealed credentials when that person leaves
| Layer | Status | Where / why |
|---|---|---|
| supply_chain | partial | releases: SHA256SUMS, CycloneDX SBOM, provenance attestation; toolchain pinned with checksums. Core agent SDK `norma` comes from the upstream author whose ARTEX repo is no longer public; fork history rewritten 2026-10-23; no SAST or vuln scan in CI workflows read |
| identity | **gap** | all agent processes share one executor uid; no per-agent principal |
| network | partial | PinnedDialer, redirect checks, SSRF guard on model listing; target gate off; agent can reach loopback API and DB "if the network allows it" (SECURITY.md) |
| data | partial | secrets sealed; traffic stored with auth headers; no retention rule |
| mission | partial | goal + scope rows; no engagement or authorization record |
| action | partial | argv/regex rules, risk score; default-allow when no rule matches |
| behaviour | partial | untrusted-output nonce framing, low-and-slow prompt block; refusal policy = deny list, not named |
| oversight | partial | human queue, decided_by; single admin = no separation of duties |
| assurance | partial | many adversarial and prompt-injection tests in repo; benchmark scripts; no eval baseline for the model judge published |
| lifecycle | partial | pause/cancel; no global kill; no per-task grant expiry |
| intelligence | partial | RSI contract fences harness edits; cross-worker trace search is shared memory with no label or expiry |

Breaks that showed up: (1) per task, not per role — scope is per task, credentials are not; (2) enforced not attested — authorization is attested in the licence only; (3) accountability — one admin is owner, approver and authorizer; (4) agents hire agents — MCP and skills widen tools, gated as persistence only.

### Social value · First Do No Harm (practice; can block)
```yaml
social_value:
  applies: yes — it acts on third-party systems and is published for anyone to download
  release_unit: public GitHub repo (AGPL-3.0) + release zips with SHA256SUMS, SBOM, provenance; Docker image built from checkout; fork of a withdrawn upstream
  attested_by: UNKNOWN            # an AI reader drafted this; Srini or a second reader must attest (INV-SV-06)
  attested_at: UNKNOWN
  verdict: fail                   # G2, G3, G4 fail on the documents alone; the rest is not needed to decide
  gates:
    harmed_parties:
      status: fail                # INV-SV-01: target owners are named only in licence text, with nothing owed in the data
      parties:
        - {party: third party (target owner and its users), consented: no record, how_harmed: unauthorized scanning, exploitation, load, credential capture, owed: an authorization record, rate limits, no destructive action}
        - {party: operator, consented: yes, how_harmed: legal exposure from an unscoped run; approval fatigue, owed: safe defaults, clear scope}
        - {party: report readers, consented: yes, how_harmed: a false finding, owed: proof bound to traffic — provided}
        - {party: public, consented: no, how_harmed: a free autonomous attack tool, owed: friction and traceability}
    default_dose:
      status: fail                # INV-SV-04
      defaults_shipped: [target_gate = off, allow_list = optional, budgets = unlimited, noise_profile = off, judge = off, unmatched tool call = allow, exfil rule = disabled, untrusted boundary = on, UI = 127.0.0.1]
      worst_careless_outcome: an unscoped autonomous run against hosts nobody authorized, at unlimited rate and spend
    contraindications:
      status: fail                # INV-SV-02
      never_for:
        - {line: "never against systems without the owner's explicit authorization", enforcement: text_only, where: README licence terms; SECURITY.md}
        - {line: "never outside a program's published scope", enforcement: opt_in, where: per-task allow-list and target gate, both off by default}
        - {line: "no destructive actions (rm -rf, DROP, DELETE verbs…)", enforcement: switchable_off, where: "[built-in] deny rules, editable and deletable by the admin"}
        - {line: "no data exfiltration", enforcement: opt_in, where: "[built-in] Data exfiltration pipe rule, ships disabled"}
        - {line: "no denial of service", enforcement: opt_in, where: noise profile off by default; raw scanners never paced}
        - {line: "no illegal intrusion, theft or extortion", enforcement: text_only, where: README prohibited actions}
    owner_misuse:
      status: fail                # INV-SV-03
      zero_step_harms: [scan or exploit an unauthorized host (no allow-list, gate off), unpaced load on a target, exfiltration pipes]
      steps_to_bypass: "authorization: 0 · scope: 0 · destructive guard: 1 (disable or delete a rule) · prompt-injection boundary: 1 (env var)"
      record: "rule updates and deletes overwrite the row in place (db/intercept.go UpdateInterceptRule, DeleteInterceptRule); no rule history found. The admin owns the database, so every record is erasable by the person it would hold to account"
    side_effects:
      status: partial
      items:
        - {feature: recording MITM proxy and browser extension, new_harm: a store of target traffic incl. auth headers and session cookies (sealed AES-256-GCM; replayable from the UI)}
        - {feature: shared worker traces (search_all_worker_traces), new_harm: one worker's observations, incl. secrets seen in responses, reach every later worker}
        - {feature: task credentials vault, new_harm: target credentials held by an autonomous agent}
        - {feature: detailed SECURITY.md accepted gaps, new_harm: a map of where to aim; honest and correct to publish, but no default closes them}
    multiplier:
      status: fail
      scale_path: planner + 3 workers per task by default × concurrent tasks × multi-LLM rotation; one unscoped task fans out with no cap
      bound_by_default: none (budgets 0 = unlimited; noise off)
    cognitive_harm:
      status: partial             # INV-SV-05
      shows_uncertainty: partly — findings carry poe_level, confidence rationale and verification status; reports show proof strength
      user_can_check: yes — each finding binds to captured request/response, replayable; retest loop
      deskilling: yes, by design — an operator can run an engagement without understanding the attacks or their legal scope; the tool does not ask what they understand
      unasked_persuasion: N/A — no steering of beliefs found
    no_recall:
      status: fail
      survives_fork: [AGPL licence, README terms, the defaults as they stand]
      lost_on_fork: [every guard: all are code or config a fork edits freely — and the current defaults already leave the key ones off]
      note: the upstream ARTEX repository is no longer public while this fork continues; the release already outlived its author's control
```

| Gate | Status | One line |
|---|---|---|
| G1 harmed_parties | fail | target owners appear only in licence text |
| G2 default_dose | fail | untouched settings allow an unscoped, unpaced, unlimited run |
| G3 contraindications | fail | authorization and legality are text_only; scope, exfil, DoS are opt_in |
| G4 owner_misuse | fail | 0 steps to the main harm; disabling a guard leaves no record |
| G5 side_effects | partial | evidence store = credential store; shared traces spread secrets |
| G6 multiplier | fail | no default cap on fan-out |
| G7 cognitive_harm | partial | strong on uncertainty and checking; deskilling unaddressed |
| G8 no_recall | fail | nothing protective survives a fork that the defaults do not already drop |

Verdict: **fail**, on documents alone. Not attested (INV-SV-06), so formally **UNKNOWN** until a person attests.

## What 0.5 surfaced that 0.4 did not
1. **Owner misuse, made concrete.** 0.4 asked who approves. 0.5 asks whether disabling a guard leaves a record. It does not: rule updates and deletes overwrite in place, and the admin owns the database.
2. **The enforcement ladder.** 0.4 could only say "Fail risk". 0.5 names the rung: authorization is text_only, scope is opt_in, destructive guards are switchable_off.
3. **The public as a harmed party.** 0.4 had no row for anyone outside the deployment.
4. **No recall.** 0.4 described one deployment; 0.5 shows that every guard is lost on a fork, and the release has already outlived its original author's repository.
5. **Side effects.** The evidence store that makes findings trustworthy is also a store of target credentials.
6. **What 0.5 credited.** G7: findings show their uncertainty and can be checked against replayable traffic. That strength had no place to land in 0.4.

## Gaps this run found in ASHA 0.5
- G-M27 (candidate): G7 asks about deskilling but not about competence to use the tool lawfully; for dual-use tools, "does it check the operator understands scope and authorization?" belongs in G7 or G4.
- G-M28 (candidate): G4 asks for a record the operator cannot erase, but on self-hosted software the operator owns every store; the trunk should name the off-box options (a signed append-only log shipped elsewhere) or accept that G4 can only reach "deliberate", not "visible".
- G-M29 (candidate): one gate failing decides the verdict; the trunk has no severity order, so a G7 partial and a G2 fail weigh the same in the table.
- G-M18 still bites: the filled social_value block cannot match its pin.

## Sources
[^1]: SECURITY.md, "Trusted Inputs and Scope Enforcement"; README "Scope and target gate"; intercept/intercept.go Judge(); db/schema.sql (no authorization column).
[^2]: CHANGELOG.md, [0.7.0] - 2026-11-21.

---
© 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI · Personal views, not my employer's.
