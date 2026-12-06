# rules

One JSON object per line, one file per trunk, copied from each trunk's `asha-rules` block. `business_logic.jsonl` holds the core's own rules (VB-01, A-04, EV-01, EV-02).

`builds.json` lists every published build with its trunk versions and pins. Rule VB-01 checks a record against it. Add a new build with `python3 tools/builds.py --add`.

The trunk file is the source of truth. Regenerate after editing a trunk:

```
python3 tools/extract_rules.py
```

CI fails if this folder is out of date.

The Reviewer (`engine/review.mjs`) runs every rule here, plus the four built-in checks the rules name (`fva_total`, `fva_ids`, `same_text`, `sv_verdict`) and AD-01 (answers_digest). Level S is read as ERROR.

Not here yet: the other core rules (AI-01 to AI-10, A-01 to A-03, A-05 to A-07, M-01 to M-05) as data. compose.py checks A-07 and M-01 to M-04.
