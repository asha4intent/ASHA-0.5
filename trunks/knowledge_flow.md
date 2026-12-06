---
trunk_id: knowledge_flow
trunk_version: 0.1.1
requires_core: 0.5
kind: practice
status: draft
tag: KF
inv_prefix: KF
parent: none
---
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
