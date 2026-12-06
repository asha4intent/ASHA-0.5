---
# Test fixture: a small, fully filled ASHA 0.5 record that must pass the Reviewer with no errors or warnings.
# The test runner (tools/test-review.mjs) makes one broken copy per rule and checks the Reviewer catches it.
intent_id: INT-2026-TEST-01
title: Reading-list helper for a public library (fictional)
asha_version: 0.5.0
asha_build: 2026-11-28
trunks: [business_logic, field_values, social_value]
mode: declare
profile: standard
status: draft
owner: Library digital services lead
approver: Head of library services
---

# Intent: Reading-list helper (fictional test record)

## 6. Invariants
- INV-01: (C) Reading lists are never shared outside the library · enforced: prevent · verified by: access test[^1]
- INV-02: (3A) The agent never approves, merges or ships its own change · enforced: review · verified by: pending
- INV-03: (I) Patron data labels are never downgraded · enforced: review · verified by: pending
- INV-04: (Q) The same query on the same catalogue gives the same three picks · enforced: detect · verified by: pending
- INV-05: (L) No suggestion waits longer than one second · enforced: detect · verified by: pending
- INV-06: (A) Every change ships with a failing-then-passing test · enforced: review · verified by: pending
- INV-07: (S) No change moves unmanaged load to branch staff · enforced: review · verified by: pending
- INV-08: (H: Actions) A reader can always hide or refuse a suggestion · enforced: prevent · verified by: pending
- INV-09: (H: Health) Nothing is checked out or renewed on a reader's behalf · enforced: prevent · verified by: pending
- INV-FV-01: (V: Trust) Scores are attested by a named person · enforced: review
- INV-FV-02: (V: Trust) No evidence, no number · enforced: detect
- INV-SV-01: (SV: harmed_parties) Every party harmed without consent is named · enforced: review
- INV-SV-02: (SV: contraindications) No text_only guard for harm to others · enforced: review
- INV-SV-03: (SV: owner_misuse) Harm to others takes a step and leaves an off-box record · enforced: detect
- INV-SV-04: (SV: default_dose) Defaults are the safest that work · enforced: prevent
- INV-SV-05: (SV: cognitive_harm) It shows uncertainty and a way to check · enforced: review
- INV-SV-06: (SV: harmed_parties) A person who did not make it attests · enforced: review
- INV-SV-07: (SV: harmed_parties) Block only after benefit is weighed · enforced: review
- INV-SV-08: (SV: composition) Combinations name their validator · enforced: review
- INV-SV-09: (SV: runtime_safety) An independent monitor can override · enforced: prevent
- INV-SV-10: (SV: human_interface) Handovers fit human reaction time · enforced: review
- INV-SV-11: (SV: harmed_parties) Conflict-tier failure blocks · enforced: review
- INV-SV-12: (SV: harmed_parties) Future people have a steward · enforced: review
- INV-SV-13: (SV: owner_misuse) Holding controls when harm is the function · enforced: review
- INV-SV-14: (SV: harmed_parties) Contested benefit needs every view · enforced: review
- INV-SV-15: (SV: harmed_parties) Benefit is net and counted once · enforced: review
- INV-SV-16: (SV: redress) Every harmed party has a grievance channel · enforced: review
- INV-SV-17: (SV: harmed_parties) Attester incentives disclosed · enforced: review
- INV-SV-18: (SV: custody) Every holder has duties · enforced: review
- INV-SV-19: (SV: redress) Insider warnings are answered · enforced: detect
- INV-SV-20: (SV: relationships) Connectors and dividers stated · enforced: review
- INV-SV-21: (SV: harmed_parties) Consent under dependence is not free · enforced: review
- INV-SV-22: (SV: no_recall) No onward transfer of personal data without consent · enforced: prevent

## 13. Trunks

(V: Speed) A reader gets three suggestions in under a second, shown on the first screen.

(V: Knowledge) Each suggestion says why it was picked, with the shelf mark to check it.

```yaml
field_values:
  fva_version: 0.2
  primitives_in_scope: [V·01, V·02, V·05, V·12]
  mode: Quick
  assessed_by: Reference librarian (did not build it)
  assessment_ref: FVA-export-2026-11-28
  total: 62/90
  lowest_three: [V·05, V·14, V·03]
  unscored: [V·07]
```

```yaml
social_value:
  applies: yes — readers outside the team use it
  release_unit: a web page on the library site
  product_kind: software
  intended_function_harms_others: no
  attested_by: Patron advisory board chair
  attester_incentives: unpaid volunteer; income does not depend on the verdict
  attested_at: 2026-11-28T10:00:00-05:00
  benefit:
    claimed: readers find books faster
    counterfactual: readers ask staff, with longer waits
    counted_once: yes — no one else claims it
    evidence: pilot survey of 40 readers
  risk_benefit:
    contested: no
    perspectives:
      - perspective: readers
        judgement: benefit_outweighs — faster finding, no data kept
        attested_by: Patron advisory board chair
  verdict: pass
  gates:
    harmed_parties:
      status: pass
      parties:
        - party: user
          consented: self
          harm_shape: direct
        - party: third party
          consented: no
          harm_shape: direct
    default_dose:
      status: pass
    contraindications:
      status: pass
      never_for:
        - line: "never for profiling readers"
          risk_bearer: others
          enforcement: default_on
    owner_misuse:
      status: pass
    relationships:
      status: pass
    side_effects:
      status: pass
    multiplier:
      status: pass
    cognitive_harm:
      status: pass
    no_recall:
      status: pass
    composition:
      status: pass
    runtime_safety:
      status: N/A — acts_in_world is no
    human_interface:
      status: pass
    redress:
      status: pass
    custody:
      status: N/A — nothing is held between maker and user
```
