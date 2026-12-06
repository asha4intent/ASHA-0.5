# ASHA 0.5

**ASHA (आशा, hope): Awareness of Systems and Humanity for Agents.**

An intent template for automatons, their creators and drivers.

It helps them be clear about intentions and consequences, seen from humanity's view: Vasudhaiva Kutumbakam, the world (vasudha, the earth itself) is one family.

**ASHA 0.5 · build 2026-12-04**

This repository is the public snapshot of ASHA 0.5. It changes only to fix errors in 0.5; work toward 0.6 happens elsewhere, and this snapshot will be archived when 0.6 is published.

Canopy: systems (CLA3ASIQ) and humanity (HUMS) · Trunks: business_logic core · lean_agile 0.1.1 · knowledge_flow 0.1.1 · field_values 0.1.3 · agent_staff 0.1.2 · social_value 0.3.9 · earth 0.1.1 · info_commons 0.1.1

**Evidence so far: all tests are a document-level reading by the author with an AI, most often re-read with hindsight insights. None is a blind test, and no reader has yet run ASHA on their own product. This repo and related LinkedIn posts are invites for you to test.**

A copy dated earlier, or with no build stamp, is an earlier build. Copies shared on 2026-11-22 are earlier builds.

Status: working draft, shared for experiments. ASHA stays at version 0.5.

---

## Scope

New to the terms? See [GLOSSARY.md](GLOSSARY.md).

ASHA is an intent template for automatons and for the people who create and drive them. Automatons here means AI agents, automation that decides, devices that act, and idea products such as frameworks and books. It asks them to say, before building, for one built option, or after running, what the thing may do, what must always hold, who can be harmed, who benefits, and what evidence would show it. It is for making intent and consequence explicit, checkable, and comparable (across similar intents or products) by someone who was not there. It is not a certification, not a legal opinion or proof of compliance, and not a substitute for regulators or safety standards. A filled ASHA is a set of claims until a person who did not make the product attests to them.

## Not for

ASHA is not a certification, not a legal opinion or proof of compliance, and not a substitute for regulators, safety standards or a security review.

A filled ASHA is a set of claims. It says what was asked and what was found, at a stated depth, on stated evidence. Until a person who did not make the product attests it, its verdicts stay claims.

## What you may say after using it

After using ASHA, say what was done, with its limits: "assessed with ASHA 0.5 (build …), depth first_pass or full, verdict X, attested by Y on date Z", or "not attested".

Never say "ASHA-certified", "ASHA-approved" or "ASHA-compliant". A score is never a rating of safety, and never stands without the verdict and who attested it.

## Which trunk when

| Compose this trunk | When |
|---|---|
| Business logic (core) | always |
| Social value | anything released beyond the team that made it |
| Agent as Staff | an agent acts or decides |
| Lean and Agile | an agent changes code or asks people to confirm |
| Knowledge flow | an agent combines sources into an output |
| Field_Values | you score the value one party gets |
| Earth | the footprint isn't negligible at plausible scale |
| Information commons | outputs can reach people beyond the user |

A fuller map from product type to trunks is planned.

---

## The canopy and the trunks

The canopy stands on its own: seven CLA3ASIQ systems lenses and six HUMS humanity domains, the 13 tagged lens lines in §1–§5. The canopy decides what is asked; the trunks decide how deep. There is no canopy without trunks, and no new trunk without a strong canopy.

| Part | Module | Version | Kind | State |
|---|---|---|---|---|
| Canopy | systems (7) and humanity (6) | in core | canopy | always asked in full |
| 1 | Business logic (core) | in core | core | always present |
| 2 | Lean and Agile | lean_agile 0.1.1 | practice | draft |
| 3 | Knowledge flow | knowledge_flow 0.1.1 | practice | proposed, untested |
| 4 | Field_Values (entity view) | field_values 0.1.3 | practice | draft |
| 5 | Agent as Staff (lens) | agent_staff 0.1.2 | perspective | warns only |
| 6 | Social value (network view) | social_value 0.3.9 | practice | 14 gates; tested on nine cases (document-level readings) |
| 7 | Earth | earth 0.1.1 | practice | untested |
| 8 | Information commons | info_commons 0.1.1 | practice | untested |

Trunks stay in 0.x lines that don't look like ASHA's own number.

## Depth and scores

`depth: first_pass` asks the marked checks only: the canopy's 13, Trunk 1's 16, and each composed trunk's own (2 to 6, plus Social value's 4 triggered ones). That is 29 checks at the least, and 35 for core plus Social value. `depth: full` asks everything.

Each check scores 0–5. Each part (the canopy's two sides and every composed trunk) scores the mean of its checks, with its coverage. The tree score is the plain mean of the parts, and the weakest part is always shown beside it.

A score never decides a verdict, and a first pass never gives a pass. First-pass and full scores are never compared.

## Three ways in

| To | Use | Where |
|---|---|---|
| understand | a grounded explainer, loaded only with this repo's files | `explainer/` |
| do | the ASHA skill: one question at a time, UNKNOWN by default | `SKILL.md` |
| check and attest | the Reviewer: plain code runs every rule and explains each finding in plain words | `engine/review.mjs`, `tools/review.mjs`; the SPA (`spa/`) is next |

The template text wins over the explainer.

The AI never attests.

## Layout

```
ASHA_intent.md       the composed template (built from core/ and trunks/; CI checks they match)
core/core.md         Trunk 1, with a slot for each trunk
trunks/<id>.md       one file per trunk: manifest + block, loaded only when triggered
rules/<id>.jsonl     the core's and each trunk's Reviewer rules as data (generated from core/ and trunks/)
rules/builds.json    every published build, with its trunk versions and pins (the Reviewer checks records against it)
tools/builds.py      adds the current build to rules/builds.json; CI checks it is there
schema/              JSON schema for a filled ASHA record (draft)
tools/compose.py     verify, repin, split, compose (standard library only)
tools/extract_rules.py  copies asha-rules blocks into rules/
engine/review.mjs    the Reviewer: runs every rule on a filled record (browser and Node; no network)
tools/review.mjs     the Reviewer from the command line
tools/test-review.mjs  tests the Reviewer: one clean record, one broken copy per rule
spa/                 the checking and attestation app (planned)
examples/artex/      the worked example: ARTEX read through ASHA 0.5, filled end to end (describe mode)
explainer/           source list and test questions for the grounded explainer
reference/           the 42-page 0.5 carousel with template (PDF) and its HTML source
tools/carousel_gen.py  builds the carousel from ASHA_intent.md
history/             ASHA 0.4, reconstructed from the released PDF; the 2026-11-22 ARTEX reading
CHANGELOG.md         builds and trunk versions
GLOSSARY.md          one line for each term: CLA3ASIQ, HUMS, tiers, rungs, the Sanskrit terms
```

## Check it yourself

```
python3 tools/compose.py verify ASHA_intent.md
python3 tools/compose.py compose core/core.md trunks -o /tmp/ASHA_intent.md && cmp /tmp/ASHA_intent.md ASHA_intent.md
python3 tools/extract_rules.py --check
python3 tools/builds.py --check
node tools/test-review.mjs
```

Review a filled record:

```
node tools/review.mjs my_record.md
```

Only plain code decides a finding. A model may draft and explain; it never decides and never attests.

A structural pass proves the file is complete, not that the system obeys it.

## Be honest about these

1. The 0.5 template was rebuilt from the 0.4 PDF and then edited. The original 0.4 source and compose.py are lost, so this repo is now the source. Eight lines split by the rebuild were found and rejoined in build 2026-11-28; wording elsewhere may still differ from the lost source.

2. compose.py was rebuilt on 2026-11-24 from §13 and rules A-07, M-01 to M-04. All seven 0.5 pins verify with it. The reconstructed 0.4 still shows two pin mismatches (field_values, agent_staff), from the PDF rebuild.

3. A pin covers the template block (the questions); `answers_digest` covers the filled record (the answers) and is recorded when a person attests.

4. Every test so far is a document-level reading by the author with an AI. None is a blind or reader-run test.

5. Review scores (DQR, FVA, HUMIN) are AI drafts until a person attests them.

## Feedback

Report problems with ASHA itself, its wording, its rules or its Reviewer, as a GitHub issue on asha4intent/ASHA-0.5.

If an ASHA record about a product harms or misrepresents you, you can raise that as an issue too. If it involves private details, email srini.m.kasturi@gmail.com instead, and it stays private.

## Licence

Text: CC BY 4.0 (`LICENSE-docs.md`). Code: Apache-2.0 (`LICENSE`). Trademarks: `NOTICE`.

---
© 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI · Personal views, not my employer's.

CLA3ASIQ™ and HUMS™ are trademarks of Srinivasa M. Kasturi.
