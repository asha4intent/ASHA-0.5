# Changelog

ASHA stays at 0.5. Builds are stamped by date; each build lists its trunk versions.

## ASHA 0.5 · build 2026-12-04

The build to cite. Trunk versions as in build 2026-11-30, except social_value 0.3.9.

- Social value 0.3.9 (G-M77): low-risk exits asked first. read_only yes takes out G4, acts_in_world no takes out G10, public_data_only yes takes out G14 (unless physical or a device). Rule SV-08 catches an exit that contradicts a gate.
- Core rules as data (`rules/business_logic.jsonl`), run by the Reviewer:
  - VB-01: asha_version, asha_build and every trunk version and pin must match a published build in `rules/builds.json`.
  - A-04: INV-01 to INV-09 present, each with its own lens tag, defined once, never renumbered.
  - EV-01 and EV-02: Closed at needs a source and never appears in a describe; every ticked event class names its record.
- Describe-mode invariants score by their document-level verdict.
- Known gaps G-M78 to G-M82 logged from a run on a public MCP server.
- Amended the same day: "Not for", what you may say after using ASHA, and where to send feedback (GitHub issues), in the README and the template; describe-mode wording in §6 and §9; GLOSSARY.md; issue forms.
- Amended 2026-12-06: published as the public snapshot asha4intent/ASHA-0.5; feedback links point there. No question, field, rule or pin changed.
- Worked example ARTEX refilled end to end against this build; the 2026-11-22 reading moved to `history/`.
- 53 Reviewer tests.

## ASHA 0.5 · build 2026-11-30

Trunk versions as in build 2026-11-29; no trunk changed.

- Known gaps brought up to date: G-M70 resolved (the first-pass path is defined), G-M12 partly resolved (the four built-in checks are implemented in the Reviewer).
- Carousel rebuilt from this build.

## ASHA 0.5 · build 2026-11-29


| Part | Version |
|---|---|
| canopy | in core |
| business_logic | core |
| lean_agile | 0.1.1 |
| knowledge_flow | 0.1.1 |
| field_values | 0.1.3 |
| agent_staff | 0.1.2 |
| social_value | 0.3.8 |
| earth | 0.1.1 |
| info_commons | 0.1.1 |

- The canopy stands on its own, never part of a trunk: the 13 tagged lens lines in §1–§5, always asked in full.
- First pass: `depth: first_pass | full`. The first-pass checks are data in each part (asha-checks blocks): canopy 13, Trunk 1 16, Lean and Agile 5, Knowledge flow 3, Field_Values 2, Agent as Staff 6 (1 if it does not apply), Social value 6 plus 4 triggered, Earth 2, Information commons 2. A first pass never gives a pass.
- Scores 0–5: each check, each part (the canopy's two sides and every composed trunk), and the tree as the plain mean of the parts, with the weakest part beside it. A score never decides a verdict. The Reviewer computes them.
- Every trunk moved a patch version for its checks block; pins recomputed.

## ASHA 0.5 · build 2026-11-28

The first build from this repo.

| Trunk | Version |
|---|---|
| business_logic | core |
| lean_agile | 0.1.0 |
| knowledge_flow | 0.1.0 |
| field_values | 0.1.2 |
| agent_staff | 0.1.1 |
| social_value | 0.3.7 |
| earth | 0.1.0 |
| info_commons | 0.1.0 |

- `asha_build: 2026-11-28` added to the template front matter.
- Amended the same day: this repo is now the source, since the original 0.4 source is lost. Eight lines split by the rebuild from the PDF were rejoined; two of them broke the YAML of the front matter and the Field_Values block. Social value's ladder sentence now includes designed_in, and its header says nine cases.
- Amended again: an evidence label in the template header, §13, the README and the carousel cover says every test so far is a document-level reading by the author with an AI. 
- Amended again: the Reviewer is built (`engine/review.mjs`, with a command-line tool and tests). It runs every trunk rule and the four built-in checks, and says each finding in plain words. Social value gains harm_falls_on per failing gate; answers_digest closes G-M18 (rule AD-01); level S is read as ERROR.
- Amended again: a scope statement and a short trunk guide, in the README and above §1 of the template.
- Versions: field_values 0.1.1 → 0.1.2, agent_staff 0.1.0 → 0.1.1, social_value 0.3.4 → 0.3.7; pins recomputed. No question, field or rule changed.
- Carousel rebuilt from this build: the stamp and trunk versions on the cover, the stamp on every template page. Generator in `tools/carousel_gen.py`.
- Repo scaffold: template split into `core/` and `trunks/`; recomposing gives a byte-identical `ASHA_intent.md`. Trunk rules copied to `rules/*.jsonl`. CI runs verify, the round trip and the rules check.

## Earlier builds of 0.5 (not stamped)

- 2026-11-24: pins recomputed with the rebuilt compose.py. Template text as on 2026-11-22.
- 2026-11-22: copies shared that day are earlier builds. Trunk 6 went 0.1.0 → 0.3.4 that day, and Trunks 7 and 8 were added.

The detailed change notes for each trunk are at the end of `ASHA_intent.md`.

## ASHA 0.4

Released as a PDF. The source and compose.py are lost. `history/` holds the reconstruction from the PDF.
