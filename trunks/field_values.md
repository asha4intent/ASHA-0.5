---
trunk_id: field_values
trunk_version: 0.1.3
requires_core: 0.5
kind: practice
status: draft
tag: FV
inv_prefix: FV
parent: none
---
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
