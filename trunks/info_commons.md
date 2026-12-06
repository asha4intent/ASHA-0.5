---
trunk_id: info_commons
trunk_version: 0.1.1
requires_core: 0.5
kind: practice
status: draft
tag: IC
inv_prefix: IC
parent: none
---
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
