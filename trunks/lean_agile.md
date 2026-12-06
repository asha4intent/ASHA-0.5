---
trunk_id: lean_agile
trunk_version: 0.1.1
requires_core: 0.5
kind: practice
status: draft
tag: LA
inv_prefix: LA
parent: none
---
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
