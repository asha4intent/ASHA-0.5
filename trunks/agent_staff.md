---
trunk_id: agent_staff
trunk_version: 0.1.2
requires_core: 0.5
kind: perspective
status: draft
tag: AS
inv_prefix: AS
parent: none
---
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
