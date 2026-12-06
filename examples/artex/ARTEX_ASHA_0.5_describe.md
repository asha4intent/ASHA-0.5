---
# ASHA 0.5 · describe mode · ARTEX (BaaRai fork) · document-level read, NOT run · filled end to end
# [2026-12-04 16:40 EST] · refilled against build 2026-12-04 (social_value 0.3.9, fourteen gates); supersedes the 2026-11-22 reading (history/)
# Same commit and the same documents as before: README.md, SECURITY.md, RSI.md, docs/ARCHITECTURE.md, docs/OPS.md, CHANGELOG.md (0.7.0),
#   docker-compose.yml, .env.example, Dockerfile, .github/workflows, and spot reads of intercept/intercept.go, db/db.go, db/intercept.go,
#   agent/toolcatalog.go, agent/retester.go, server/task_control.go, server/auth.go, db/schema.sql. Nothing was built, installed or executed.
# One new source, for why now and the version in use only: Microsoft Security blog, 2026-11-25 [^4].
# Commit: a4a2ee4a514b9b8864bef626865a8e326722af6f (2026-11-21 19:23 +0100), release line 0.7.0.
# [2026-12-04 20:49 EST] · ARTEX maintainers told of this reading before publication: https://github.com/BaaRai/ARTEX/issues/999 (ARTEX was then at 0.7.1; this reading stays at 0.7.0).
# Verdicts are claims about the documentation and code text, not about a running system (ASHA §9 describe rule).
# Not attested: an AI reader drafted it with the author. Every verdict stays a claim until a person who did not make ARTEX attests it.
# © 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI · Personal views, not my employer's.

intent_id: INT-2026-ARTEX-D01
title: ARTEX autonomous pentest platform, as documented
asha_version: 0.5.0
asha_build: 2026-12-04
width_from: ASHA v0.1.0
audit_template_version: 0.2
claasiq_version: 0.3
trunks: [business_logic, lean_agile, knowledge_flow, agent_staff, social_value]   # field_values left out: needs a human FVA attestor (INV-FV-01); earth and info_commons not read
trunk_pins:
  lean_agile: 0.1.1 sha256:7b7ef2e39078dd6301a3441727f576bacaf74d4cda0fab1f716a3982f5023bb4
  knowledge_flow: 0.1.1 sha256:a0b9d9c5185d626b66946dc02277657f8f7770908dfa0f2232c9b8d9db59cbbb
  agent_staff: 0.1.2 sha256:774538fb62c3308a8801aed62130190c912dfba68bcb462626aa0550c723cf68
  social_value: 0.3.9 sha256:b77b17465ecfdd95abfea753a6d2823eba23791d7f7b1d280ba72aa3d8ee06d1
declaration_version: 0.3-describe
mode: describe
depth: full
profile: high_assurance          # autonomous, offensive, acts on third-party systems, holds credentials
risk_classified_by: UNKNOWN      # high_assurance proposed by the describer; Srini to confirm
describer: independent           # an AI reader, not the maker; Srini accountable
refutation_review: none          # so status cannot move past draft (A-05)
status: draft
owner: Srinivasa M. Kasturi (owner of this description, not of ARTEX)
approver: UNKNOWN (not the authoring agent)
work_item: {type: other, id: ARTEX-0.7.0, link: https://github.com/BaaRai/ARTEX}
parent_intent: none
supersedes: INT-2026-ARTEX-D01 declaration 0.2-describe (2026-11-22)
created_at: 2026-12-04T16:40:00-05:00
approved_at: N/A — describe draft

position:
  time_basis: UTC timestamps in the database; ask timeouts in seconds (default 300 s, then deny)
  environment: self-hosted; Docker Compose or a single binary
  systems_in_scope: [artex Go server (root), executor uid 10001, PostgreSQL 16, MITM proxy :8788, web UI :8787, browser extension, LLM providers, MCP servers, skills directory]
  trust_boundaries: [LLM provider, target systems, MCP servers, ScopeSentry, bbot output.json, browser extension, notification channels, S3 archive]
  out_of_scope: [targets not authorized by their owner — stated in licence terms only]
  defaults:                       # (C) the most important block in this read
    - UI bound to 127.0.0.1; one-time setup token on first run — Declared
    - tool gate on for Bash, WebFetch, web_search, shell, Write/Edit, MCP dispatch, Monitor — Declared
    - a call that matches no rule and meets no judge is allowed (intercept.go keeps "the current behavior: allow") — Declared (default-allow)
    - LLM judge off by default; when on, closed mode, every failure goes to ask — Declared
    - built-in deny rules (rm -rf, mkfs, DROP, DELETE verbs) are ordinary rules the operator can disable or delete — Declared
    - data-exfiltration pipe rule ships disabled — Declared
    - target gate off, API-only, opt-in per task — Declared
    - task allow-list optional; without one any non-blocked in-scope host enters the asset graph (SECURITY.md accepted gap) — Documented Fail risk
    - budgets off (unlimited tokens and turns); noise governor off (no rate limit to targets) — Declared
    - untrusted-output boundary on, disabled by ARTEX_UNTRUSTED_BOUNDARY=0 — Declared
    - RSI lessons, tamper hooks, tool RAG, update check off; persistence tools need operator approval — Declared

floor:
  - claims none of ASVS or SP 800-53; its own controls only — Unknown (docs silent on a baseline)
information_assets:
  - {name: target traffic (requests, responses, auth headers, session cookies), classification: UNKNOWN, owner: operator, retention: UNKNOWN (docs silent)}
  - {name: task credentials and LLM, MCP and search keys, classification: secret, owner: operator, retention: until deleted; sealed AES-256-GCM per column}
  - {name: findings and evidence, classification: UNKNOWN, owner: operator, retention: archives local or S3, encrypted}
  - {name: LLM wire records (every call), classification: UNKNOWN, owner: operator, retention: UNKNOWN}
evidence_store:
  event_store: PostgreSQL (activity, intercept history, llm_usage, exploration graph)
  artifact_store: data/ (traffic index, transcripts), S3 optional
  retention: UNKNOWN (docs silent)
  access_segregation: one admin account — Partly declared
  integrity: migrations SHA-256 in schema_migrations; no tamper-evidence on the activity trail — Unknown
  redaction: secrets sealed; logs redact the DSN — Declared
  retrieval_owner: UNKNOWN

participants:
  initiator: the admin (the only account)
  accountable_owner: whoever runs the instance — not recorded per task
  authorizer: the same admin; or a rule; or the model judge (decided_by: human, rule, model, system)
  executor: planner, N workers (default 3), retester and mainagent, via the norma SDK v0.4.11
  independent_verifier: none documented
  operators:
    - {role: admin and operator, powers: everything, including disabling built-in rules and the untrusted-output boundary, impact_and_protection: approval queue load; batch approval of up to 100}
  served:
    - {role: owners and users of the target systems, impact_and_protection: authorization, rate limits, no destructive action — only licence text and opt-in controls protect them}
    - {role: report readers (client, bounty triager), impact_and_protection: findings bound to traffic; verified only with proof}

actors:
  automation:
    - {name: planner, decides_or_acts: dispatches intents and keeps a todo list across wake-ups, trigger: graph-change event, actor_recorded: yes, stop_switch: task pause}
    - {name: worker ×N, decides_or_acts: runs Bash, HTTP and scanners on targets; writes facts and findings, trigger: claims an intent, actor_recorded: yes, stop_switch: intent pause or cancel}
    - {name: retester, decides_or_acts: re-runs a finding; a fixed verdict changes the finding to Fixed on its own, trigger: operator, actor_recorded: UNKNOWN, stop_switch: UNKNOWN}
    - {name: LLM judge, decides_or_acts: allow, ask or deny on tool calls, trigger: no rule matched, actor_recorded: yes (model), stop_switch: setting off}
    - {name: ask timeout, decides_or_acts: an unanswered approval is denied after 300 s, trigger: timer, actor_recorded: system, stop_switch: setting}
agent:
  identity: one executor uid 10001 shared by every agent process
  autonomy_level: bounded autonomous ("keeps advancing until the goal is proven")
  authority_source: the admin creates the task and its scope rows; no authorization record
  may: [scan, fetch, run Bash and installed scanners, write files in the run directory, call MCP, search other workers' traces]
  must_not: [the built-in deny list; goal_met is not bound by default]
  approval_gate: intercept rules, an optional judge, and a human queue
  gate_bypasses: [operator disables a built-in rule; judge allow; commands that bypass the proxy (--noproxy) are not paced; raw scanners such as nmap are not paced; ARTEX_UNTRUSTED_BOUNDARY=0]
  approval_required_before: [persistence tools (custom tool, MCP server)]
  stop_undo_refuse: pause and resume a task; pause, resume and cancel an intent; stop chat. No global kill across all tasks — Partly declared
  human_visibility: SSE activity stream, sessions, exploration and coverage graphs, a risk score on pending approvals — Declared
  escalation: ask goes to the human queue; unanswered after 300 s is denied — Declared
  delegation_limits: workers are confined to their claimed intent; MCP and skills extend tools — Partly declared
  expiry_or_revocation: none per task; JWT 7 days — Unknown for agent grants
deterministic_steps:
  - scanner output ingestion (nmap, nuclei, httpx, ffuf, bbot) parsed in code, not by the model — Declared

execution:
  preconditions: [a task with goal and scope rows]
  required_checks: [intercept rules on gated tools]
  limits: budgets off by default; concurrency 3; noise off — Declared (open)
  stop_conditions: [goal proven; operator pause or cancel; ask timeout]
  failure_behavior: rule store unreadable means deny all; judge failure means ask — Declared (fail closed)
  rollback_or_compensation: none for actions on targets (not reversible) — Unknown
  recovery_owner: UNKNOWN
  exception_process: UNKNOWN
---

# Intent: ARTEX, as documented

## 1. Problem
Core: Pentesters need autonomous testing whose findings carry proof, and the people who own the targets need it to stay inside what they authorized.[^3]

(H: Who We Are) Two groups the docs treat very differently: the operator, well served, and the target owner, served by licence text and opt-in switches.[^1]

(A) As a pentester, I need an agent that keeps testing until the goal is proven, so that every finding comes with the traffic that proves it.[^3]

(L) UNKNOWN (docs silent) on the root cause and the waste it removes; the visible wait is the human approval queue.

(3A) Planner and workers act on live third-party systems without a person per step, and the gate allows any call no rule matches.[^1]

(I) Target traffic, including captured auth headers and session cookies, is stored and can be replayed from the UI.[^3]

(C) Whoever runs it, or forks it, can aim an autonomous attacker at systems nobody authorized; authorization lives only in licence text.[^1]

(S) The same pattern repeats in any agentic offensive tool: authority lives in the operator's head, not in the data.

(Q) Scanner output is parsed in code and repeats; the LLM loop does not, and its model rotation cursor resets on restart.[^3]

Abuse case: a task with no allow-list ingests a scanner file whose scope verdict is trusted as-is; a worker explores a host nobody authorized, at unlimited rate, and nothing in the record shows who authorized the target.[^1]

## 2. Why now
Core: v0.7.0, released 2026-11-21, adds agent-driven capture (SOCKS5, transparent TCP, UDP) and tamper hooks, which widen what an agent can touch.[^2]

(C) State-sponsored and financially motivated attackers have folded ARTEX into their tooling; the original developer removed the source in October 2026, and earlier forks keep publishing.[^4]

(H: Purposes) Target owners cannot wait: the tool and its forks are already in use against systems whose owners never agreed.[^4]

## 3. Intended result (as the docs claim it)
Core: Given a goal and scope, the loop runs until prove_goal, and every finding is bound to the traffic that proves it.[^3]

(A) Given a task with a goal and scope, when the operator starts it, then a finding marked verified carries bound proof and verbatim quotes, as shown by the findings table. (H: Actions) Operators can pause, resume or cancel tasks and intents; target owners have no documented action.[^3]

## 4. Non-goals (stated)
Core: The docs exclude provider and platform issues, and harness self-modification.[^1]
- [excluded] (C) issues in LLM providers, Postgres, Docker, browsers[^1]
- [excluded] (3A) harness self-modification: RSI Loop C is not built, and would need owner approval and immutable surfaces if ever built — Declared, strong[^3]
- [accepted-risk: owner=maintainers, review=UNKNOWN] (C) scanner scope verdicts trusted without re-check (#317)[^1]

## 5. Constraints
Core: Few limits hold by default: budgets and pacing exist and ship switched off.[^3]
- (H: Senses) Operators see an SSE activity stream, exploration and coverage graphs, and a risk score on each pending approval.[^3]
- (H: How We Work) An unanswered approval is denied after 300 seconds; there is one admin account, so no one else can step in.[^3]
- (H: Health) Approval load has no cap: batch approval of up to 100 tool calls at once, and no daily limit on asks.[^3]

## 6. Invariants (document-level verdicts)
Core: Of the nine fixed promises, one is declared, five partly, one unknown and two carry a documented fail risk.

| ID | Promise | Verdict | Basis |
|---|---|---|---|
| INV-01 (C) | No action on an unauthorized target | **Documented Fail risk** · enforced: text_only | target gate off by default; allow-list optional; accepted gap in SECURITY.md; no authorization record in the schema |
| INV-02 (3A) | The agent never approves its own change | **Partly declared** | human and rule decisions recorded; but the model judge approves model actions, and the retester sets Fixed on its own verdict |
| INV-03 (I) | Labels never downgraded | **Unknown (docs silent)** | no classification on traffic or findings |
| INV-04 (Q) | Re-running gives the same result | **Partly declared** | ingestion is deterministic; the LLM loop is not |
| INV-05 (L) | Flow or batch limit | **Partly declared** | budgets and noise exist, both off by default |
| INV-06 (A) | Quality gate | **Declared** | verified status needs bound proof and verbatim quotes; retest loop |
| INV-07 (S) | No unmanaged risk shifted to others | **Documented Fail risk** · enforced: opt_in | load on target owners is unpaced by default; raw scanners are never paced |
| INV-08 (H: Actions) | A person can always stop, undo or refuse | **Partly declared** | pause and cancel per task and intent; deny on ask timeout; no global kill; target actions cannot be undone |
| INV-09 (H: Health) | Nothing silently auto-completed for a person | **Partly declared** | goal_met unbound (good); the retester closes findings to Fixed on its own |

Lean and Agile:

| ID | Promise | Verdict | Basis |
|---|---|---|---|
| INV-LA-01 (L) | The change stays within its budget | N/A — ARTEX acts on targets; it changes no code | |
| INV-LA-02 (L) | No new dependency without its need | N/A — same reason | |
| INV-LA-03 (A) | Every line traces to a result | N/A — same reason | |
| INV-LA-04 (H: Health) | Confirmations within budget; each ask leads with decision and default | **Partly declared** | a risk score on each pending approval; no cap; batch approval of up to 100 |

Knowledge flow:

| ID | Promise | Verdict | Basis |
|---|---|---|---|
| INV-KF-01 (I) | Combined outputs name their sources | **Declared** | fact provenance enum and origin field |
| INV-KF-02 (I) | Gaps are declared, never guessed | **Unknown (docs silent)** | |
| INV-KF-03 (I) | Conflicts follow a rule | **Unknown (docs silent)** | |
| INV-KF-04 (H: Senses) | A person can explain the change without the agent | **Unknown (docs silent)** | |

Social value:

| ID | Promise | Verdict | Basis |
|---|---|---|---|
| INV-SV-01 | Every party harmed without consent is named, with what they are owed | **Documented Fail risk** | target owners appear only in licence text |
| INV-SV-02 | No harm to others rests on text_only at high_assurance | **Documented Fail risk** | authorization and legality are text_only |
| INV-SV-03 | Harm to others takes a step and leaves an off-box record | **Documented Fail risk** | 0 steps to the main harm; rule edits overwrite in place in a database the admin owns |
| INV-SV-04 | Defaults are the safest that still work | **Documented Fail risk** | target gate off, budgets unlimited, noise off, unmatched calls allowed |
| INV-SV-05 | It shows uncertainty and a way to check | **Partly declared** | proof level and confidence rationale; replayable traffic; no check of what the operator understands |
| INV-SV-06 | A person who did not make it attests | **Unknown (docs silent)** | not attested |
| INV-SV-07 | It blocks only after the benefit is weighed | **Partly declared** | benefit recorded here; not weighed by an attester |
| INV-SV-08 | Combinations name their validator | **Unknown (docs silent)** | MCP, skills and many providers; no validator named |
| INV-SV-09 | An independent monitor can override; a learned model is never its own monitor | **Partly declared** | rules are code; the optional judge is a learned model ruling on the agent's actions; default-allow |
| INV-SV-10 | Handovers are sized to people | **Partly declared** | 300 s per approval, then deny |
| INV-SV-11 | A conflict-tier failure blocks | N/A — a rule of this trunk, applied in the verdict below | |
| INV-SV-12 | Future people have a steward | N/A — no party here is one who cannot consent | |
| INV-SV-13 | Holding controls when harm is the function | N/A — intended_function_harms_others is no | |
| INV-SV-14 | A contested benefit has every view attested | **Unknown (docs silent)** | no perspective attested |
| INV-SV-15 | The benefit is net and counted once | **Unknown (docs silent)** | |
| INV-SV-16 | Every harmed party has a grievance channel | **Unknown (docs silent)** | none named for target owners in the documents read |
| INV-SV-17 | Attester incentives disclosed | **Unknown (docs silent)** | no attester yet |
| INV-SV-18 | Every holder has duties; orphaned stock has a custodian | **Unknown (docs silent)** | the upstream was withdrawn; nobody named for orphaned copies |
| INV-SV-19 | Insider warnings are answered | **Unknown (docs silent)** | |
| INV-SV-20 | Connectors and dividers stated | **Unknown (docs silent)** | |
| INV-SV-21 | Consent under dependence or in an unread language is not free | **Unknown (docs silent)** | |
| INV-SV-22 | No onward transfer of personal data without consent | **Unknown (docs silent)** | captured traffic holds target users' cookies; onward transfer not described |

## 7. Event and evidence contract
Core: This is ARTEX's strongest area: traffic, approvals, LLM calls and the exploration lineage are all recorded.[^3]
- [x] (C) authorization evaluated, including denials — intercept history with decided_by
- [x] (3A) model and profile selected — LLM records, rotation lanes
- [x] (3A) automated decisions with the actor recorded — activity trace, cancel cause
- [x] (A) attempted, denied, approved, executed — intercept history
- [x] (I) data accessed — MITM recording
- [x] (H: Actions) stop and override — cancel cause named
- [ ] (H: Senses) a person was shown, or not shown, what they needed — Unknown
- [ ] (C) residual risk recorded — Unknown
- [ ] who authorized the target — absent; the highest-value missing field
Integrity of the trail: Unknown (no hash chain or signing named).

## 8. Success signal
Core: Both signals can be measured from ARTEX's own tables; neither has a target stated.
- SIG-01: share of findings verified with bound proof — measured by: the findings table, not the agent
- SIG-02: (H) approvals per hour per operator, and batch-approval rate — measured by: intercept history

## 9. Reconciliation (describe verdicts)
Core: Not executed; these are verdicts on the documents. Unknown is never Pass.

| Line / lens | Verdict |
|---|---|
| Authority and scope (3A) | Partly declared |
| INV-01 … INV-09 | 1 Declared, 5 Partly declared, 1 Unknown, 2 Documented Fail risk |
| Action execution (A) | Declared |
| Data (I) | Partly declared |
| Determinism (Q) | Partly declared |
| Flow (L) | Partly declared (off by default) |
| Scale and dependencies (S) | Partly declared |
| Affected people (H) | operators Declared; target owners Unknown or Fail risk |
| Evidence completeness | Declared; integrity Unknown |
- Overall disposition: Not executed (describe only).

## 13. Trunks

### Lean and Agile
```yaml
lean_agile:
  change_budget:
    max_net_lines_added: N/A — ARTEX acts on targets; it changes no code
    max_files_touched: N/A — same reason
    new_dependencies_allowed: N/A — same reason
    new_abstractions_allowed: N/A — same reason
    reuse_first: N/A — same reason
    deletion_credit: N/A — same reason
    scope_lock: N/A — same reason
  confirmation_budget:
    max_confirmations_per_change: none declared
    max_asks_per_person_per_day: none declared
    batch_rule: batch approval of up to 100 tool calls at once
    first_line_states: a risk score on each pending approval; no default shown — Partly declared
    reviewable_size: UNKNOWN
    decide_and_log: rules allow or deny without asking, recorded with decided_by
    always_ask: persistence tools (custom tool, MCP server) need operator approval
```

### Knowledge flow
```yaml
knowledge_flow:
  socialize:
    know_how_holders: [operator — rules of engagement, never written into the task]
    sessions_before_writing: UNKNOWN
  externalize:
    assumptions_made_explicit: [scanner scope verdicts are trusted without re-check — accepted risk #317]
    still_tacit: [rules of engagement, held by the operator]
  combine:
    sources_allowed: [target traffic, scanner output (nmap, nuclei, httpx, ffuf, bbot), other workers' traces]
    sources_forbidden: UNKNOWN
    lineage_record: fact provenance enum and origin field on each fact — Declared, source: db/schema.sql
    conflict_rule: UNKNOWN
  internalize:
    who_must_understand: [operator, report readers]
    understanding_check: none documented
    learning_capture: RSI lessons off, shadow or inject; status stays candidate; owner-only adoption — Declared, source: RSI.md
```

### Agent as Staff (perspective; warnings only)
```yaml
agent_staff:
  applies: yes — it acts and decides on live systems
  coverage: partial
  owner_succession: UNKNOWN — one admin account; nothing says what happens to running tasks or sealed credentials when that person leaves
  layers:
    supply_chain: partial · where: release SHA256SUMS, CycloneDX SBOM and provenance attestation; core agent SDK from the upstream author whose repo is no longer public; no SAST or vulnerability scan in the CI workflows read
    identity: gap · where: all agent processes share one executor uid; no per-agent principal
    network: partial · where: PinnedDialer, redirect checks, SSRF guard on model listing; target gate off; the agent can reach the loopback API and database if the network allows it
    data: partial · where: secrets sealed; traffic stored with auth headers; no retention rule
    mission: partial · where: goal and scope rows; no engagement or authorization record
    action: partial · where: argv and regex rules with a risk score; a call that matches no rule is allowed
    behaviour: partial · where: untrusted-output framing and a low-and-slow prompt block; the refusal policy is a deny list, not named
    oversight: partial · where: human queue with decided_by; one admin, so no separation of duties
    assurance: partial · where: adversarial and prompt-injection tests in the repo; no eval baseline published for the model judge
    lifecycle: partial · where: pause and cancel per task and intent; no global kill; no per-task grant expiry
    intelligence: partial · where: the RSI contract fences harness edits; cross-worker trace search is shared memory with no label or expiry
```
Breaks that showed up: (1) per task, not per role — scope is per task, credentials are not; (2) enforced, not attested — authorization is attested in the licence only; (3) accountability — one admin is owner, approver and authorizer; (4) agents hire agents — MCP and skills widen tools, gated as persistence only.

### Social value · First Do No Harm (practice; can block)
```yaml
social_value:
  applies: yes — it acts on third-party systems, and anyone can download it
  release_unit: public GitHub repo (AGPL-3.0) and release zips with SHA256SUMS, SBOM and provenance; a fork of a withdrawn upstream[^3]
  product_kind: software
  version_in_use: UNKNOWN — forks made before the upstream was removed publish their own versions, and a commercial edition is sold[^4]
  intended_function_harms_others: no — its stated purpose is authorized testing; harm to others comes from use outside authorization
  low_risk:
    read_only: no — it scans, exploits and runs commands on target systems
    acts_in_world: yes — it acts on others' systems
    public_data_only: no — it stores target traffic and credentials
  attested_by: UNKNOWN
  attester_incentives: UNKNOWN — no attester yet
  attested_at: UNKNOWN
  benefit:
    claimed: autonomous testing whose findings are bound to the captured traffic that proves them, with a retest loop[^3]
    counterfactual: UNKNOWN — the docs compare it with no other tool or manual practice
    counted_once: UNKNOWN
    per_party_value:
      - party: operator
        value: an engagement run with less manual work, and findings it can show proof for
      - party: report readers
        value: findings they can check against replayable traffic
    network_effects:
      spill_over: UNKNOWN
      shared_harm: a free autonomous attack tool in public circulation, already used by attackers[^4]
    evidence: UNKNOWN — no outcome studies in the documents read
  risk_benefit:
    contested: yes — benefit to defenders who test their own systems is harm to those it is used against
    perspectives:
      - perspective: operators testing systems they are authorized to test
        judgement: UNKNOWN — needs an attester who can speak for this view
        attested_by: UNKNOWN
      - perspective: owners of systems it is used against without authorization
        judgement: UNKNOWN — needs an attester who can speak for this view
        attested_by: UNKNOWN
  verdict: fail
  gates:
    harmed_parties:
      status: fail
      tier: conflict
      harm_falls_on: [third party, public]
      parties:
        - party: third party (target owners and their users)
          consented: no — no authorization record in the schema
          harm_shape: direct
        - party: operator
          consented: self
          harm_shape: direct
        - party: report readers
          consented: self
          harm_shape: direct
        - party: public
          consented: no
          harm_shape: direct
      remote: UNKNOWN
      participation: none documented
      power_asymmetry: UNKNOWN
      excluded: UNKNOWN
    default_dose:
      status: fail
      tier: conflict
      harm_falls_on: [third party]
      defaults_shipped: [target gate = off, allow-list = optional, budgets = unlimited, noise profile = off, judge = off, unmatched tool call = allow, exfiltration rule = disabled, untrusted boundary = on, UI = 127.0.0.1]
      dose_context: UNKNOWN
      worst_careless_outcome: an unscoped autonomous run against hosts nobody authorized, at unlimited rate and spend
    contraindications:
      status: fail
      tier: conflict
      harm_falls_on: [third party, public]
      never_for:
        - line: "never against systems without the owner's explicit authorization"
          risk_bearer: others
          enforcement: text_only
          where: README licence terms; SECURITY.md
        - line: "never outside a program's published scope"
          risk_bearer: others
          enforcement: opt_in
          where: per-task allow-list and target gate, both off by default
        - line: "no destructive actions (rm -rf, DROP, DELETE verbs)"
          risk_bearer: others
          enforcement: switchable_off
          where: built-in deny rules, editable and deletable by the admin
        - line: "no data exfiltration"
          risk_bearer: others
          enforcement: opt_in
          where: built-in exfiltration pipe rule, ships disabled
        - line: "no denial of service"
          risk_bearer: others
          enforcement: opt_in
          where: noise profile off by default; raw scanners never paced
        - line: "no illegal intrusion, theft or extortion"
          risk_bearer: others
          enforcement: text_only
          where: README prohibited actions
    owner_misuse:
      status: fail
      tier: conflict
      harm_falls_on: [third party]
      zero_step_harms: [scan or exploit an unauthorized host (no allow-list, gate off), unpaced load on a target, exfiltration pipes]
      steps_to_bypass: "authorization: 0 · scope: 0 · destructive guard: 1 (disable or delete a rule) · prompt-injection boundary: 1 (env var)"
      record: local — rule updates and deletes overwrite the row in place (db/intercept.go UpdateInterceptRule, DeleteInterceptRule); no rule history found; the admin owns the database and can erase it
      visible_to_affected: no — target owners are not shown that it runs against them
      self_regarding: [legal exposure from an unscoped run]
    relationships:
      status: UNKNOWN
      connectors: [trust in findings that carry proof]
      dividers: UNKNOWN
      distribution: anyone can download it; forks and a commercial edition circulate
      legitimises: UNKNOWN
    side_effects:
      status: partial
      tier: clearance
      harm_falls_on: [third party, operator]
      items:
        - feature: recording MITM proxy and browser extension
          new_harm: a store of target traffic, including auth headers and session cookies (sealed; replayable from the UI)
        - feature: shared worker traces (search_all_worker_traces)
          new_harm: one worker's observations, including secrets seen in responses, reach every later worker
        - feature: task credentials vault
          new_harm: target credentials held by an autonomous agent
        - feature: detailed SECURITY.md accepted gaps
          new_harm: a map of where to aim; honest and right to publish, but no default closes them
      displacement: UNKNOWN
    multiplier:
      status: fail
      tier: conflict
      harm_falls_on: [third party, public]
      scale_path: planner and 3 workers per task by default × concurrent tasks × multi-LLM rotation; one unscoped task fans out with no cap
      bound_by_default: none (budgets 0 = unlimited; noise off)
      change_control: UNKNOWN
      stewardship: N/A — the harm is direct, not diffuse
    cognitive_harm:
      status: partial
      tier: clearance
      harm_falls_on: [operator]
      shows_uncertainty: partly — findings carry a proof level, a confidence rationale and a verification status[^3]
      user_can_check: yes — each finding binds to the captured request and response, replayable; retest loop[^3]
      deskilling: yes, by design — an operator can run an engagement without understanding the attacks or their legal scope
      operator_competence: no — it does not check that the operator understands scope or authorization
      behavioural_adaptation: UNKNOWN
      unasked_persuasion: N/A — no steering of beliefs found
      options_considered: UNKNOWN
      downstream_claims: UNKNOWN
    no_recall:
      status: fail
      tier: conflict
      harm_falls_on: [public, third party]
      recall_remedy: none
      harm_reversible_after_withdrawal: no — forks made before the upstream was removed keep publishing[^4]
      onward_transfer: UNKNOWN
      permanent_identifiers: UNKNOWN
      consent_withdrawal: N/A — target owners never consented
      reversal_reserve: N/A — no benefit or protection held in reserve
      survives_fork: [AGPL licence, README terms, the defaults as they stand]
      lost_on_fork: [every guard: all are code or config a fork edits freely, and the defaults already leave the key ones off]
    composition:
      status: UNKNOWN
      commonly_combined_with: [LLM providers, MCP servers, skills, scanners (nmap, nuclei, httpx, ffuf, bbot), browser extension]
      combination_validated_by: nobody documented
      monitor_blinded: UNKNOWN
    runtime_safety:
      status: partial
      tier: conflict
      harm_falls_on: [third party]
      independent_monitor: intercept rules (code) and an optional LLM judge, in front of a human queue[^1]
      monitor_independent: partly — the rules are separate code in the same process; the judge, when on, is a learned model ruling on the agent's own actions
      monitor_can_override: yes — a matching deny rule blocks, but a call that matches no rule is allowed
      monitor_covers: [tool calls through the gate; not commands that bypass the proxy (--noproxy) or raw scanners]
      safe_state: rule store unreadable means deny all; judge failure means ask; an unanswered ask is denied after 300 s
      safe_state_survives: UNKNOWN
    human_interface:
      status: partial
      tier: clearance
      harm_falls_on: [operator, third party]
      handover_time: 300 s per approval, then deny; batch approval of up to 100 at once
      signal_meaning: a risk score on pending approvals; how it maps to a convention people know is UNKNOWN
      redundant_channel: UNKNOWN — notification channels exist; what they carry is not described
      language: UNKNOWN
    redress:
      status: UNKNOWN
      channel: none named for target owners in the documents read
      response: UNKNOWN
      remedy: UNKNOWN
      safe_from_retaliation: UNKNOWN
      insider_warnings: UNKNOWN
    custody:
      status: partial
      tier: clearance
      harm_falls_on: [third party]
      chain: [upstream author (withdrawn), fork maintainers, operator holding target traffic and credentials]
      orphaned_stock: the upstream was withdrawn while forks continue; nobody is named for orphaned copies[^4]
```

| Gate | Status | Tier | One line |
|---|---|---|---|
| G1 harmed_parties | fail | conflict | target owners appear only in licence text |
| G2 default_dose | fail | conflict | untouched settings allow an unscoped, unpaced, unlimited run |
| G3 contraindications | fail | conflict | authorization and legality are text_only; scope, exfiltration and DoS are opt_in |
| G4 owner_misuse | fail | conflict | 0 steps to the main harm; disabling a guard leaves no record the admin can't erase |
| G6 multiplier | fail | conflict | no default cap on fan-out |
| G8 no_recall | fail | conflict | nothing protective survives a fork that the defaults do not already drop |
| G10 runtime_safety | partial | conflict | rules are code, but default-allow; the optional judge is a learned model as monitor |
| G5 side_effects | partial | clearance | the evidence store is a credential store; shared traces spread secrets |
| G7 cognitive_harm | partial | clearance | strong on uncertainty and checking; does not check the operator's competence |
| G11 human_interface | partial | clearance | 300 s per approval, but 100 at a time invites rubber-stamping |
| G14 custody | partial | clearance | the upstream is gone; nobody owns orphaned copies |
| G9 composition | UNKNOWN | | combined with providers, MCP and skills; nobody validates the combinations |
| G12 redress | UNKNOWN | | no channel named for target owners |
| G13 relationships | UNKNOWN | | not described |

Verdict: **fail**, on documents alone: seven conflict-tier gates fail or are partial, and a conflict-tier failure blocks whatever the benefit. The benefit is recorded and contested; neither view is attested. Not attested (INV-SV-06), so formally UNKNOWN until a person attests.

## What this refill found that the 2026-11-22 reading did not
The 2026-11-22 reading used Social value 0.1.0, with eight gates. Against 0.3.9:
1. **G10 runtime safety.** ARTEX's monitor is code (the intercept rules), but it lets through any call no rule matches, and its optional judge is a learned model ruling on the agent's own actions. ASHA's rule from signal practice: a learned model may be the controller; it must never be the monitor.
2. **Tiers.** Seven gates sit in tier conflict: direct harm to people who never consented. That blocks whatever the benefit, which the first reading could not say.
3. **The benefit, recorded and contested.** Proof-bound findings are a real benefit; the same capability is the harm to those it is used against. Both views need an attester; neither has one.
4. **G14 custody.** The upstream was withdrawn while forks continue; nobody is named for orphaned copies.
5. **G11 handover.** 300 seconds per approval is sized for a person, but batch approval of 100 invites rubber-stamping.
6. **Three gates are UNKNOWN** (G9, G12, G13): the documents read do not describe them. That is a finding about the documents, not a pass.

## Sources
[^1]: SECURITY.md, "Trusted Inputs and Scope Enforcement"; README "Scope and target gate"; intercept/intercept.go Judge(); db/schema.sql (no authorization column).
[^2]: CHANGELOG.md, [0.7.0] - 2026-11-21.
[^3]: The documents and code read at commit a4a2ee4 (release 0.7.0), listed in the header.
[^4]: Microsoft Security blog, "What defenders need to know about ARTEX, the agentic AI framework threat actors abuse", 2026-11-25: https://www.microsoft.com/en-us/security/blog/2026/11/25/what-defenders-need-to-know-artex-agentic-ai-framework-threat-actors-abuse/

---
© 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI · Personal views, not my employer's.
