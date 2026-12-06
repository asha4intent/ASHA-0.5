# Glossary

One line per term, as used in ASHA 0.5. The template itself is the authority; if a line here disagrees with it, the template wins.

**ASHA (आशा, hope).** Awareness of Systems and Humanity for Agents. An intent template for automatons, their creators and drivers.

**Intent record.** One filled copy of the template, for one product or system.

**Canopy.** The 13 tagged lens lines in §1–§5: seven CLA3ASIQ systems lenses and six HUMS humanity domains. Always asked in full; never part of a trunk. The canopy decides what is asked.

**Trunk.** A module that decides how deep an answer must be proven. Trunk 1 is business logic (the core); the others are composed in.

**Trunk module.** A trunk kept in its own file with a manifest, joined into ASHA_intent.md by compose.py with a pinned SHA-256 digest.

**CLA3ASIQ™ (say it: classic).** The systems lenses: C Cyber NFRs · L Lean · A Agile · 3A AI, Automation and Autonomous · S Scale · I Information · Q Quantum (read for now as determinism).

**HUMS™.** Human as Universal Modeling System. The humanity domains, read by role and never about a named person: Who We Are · How We Work · Senses · Actions · Purposes · Health.

**Tag.** A label on a line saying which lens or trunk it answers, such as (C), (H: Health) or (SV: G4).

**Build.** A dated stamp (asha_build) for each published state of the template. ASHA stays 0.5; builds change. Listed in rules/builds.json.

**Mode.** declare (before building: you make promises), describe (one built system, read from its documents: you make none) or reconcile (after execution: what was intended against what happened).

**Depth.** first_pass (a quick reading with check questions) or full (every answer proven to the trunk's standard).

**First pass.** A reading that can find a fail or end UNKNOWN, but never gives a pass.

**Invariant (INV-).** A promise the system must always keep. In describe mode each gets a document-level verdict instead.

**Score (0–5).** A measure of how well each check, part and the whole tree is answered. A score never decides a verdict.

**Verdict.** pass, fail, accepted_with_benefit or UNKNOWN. Blocking rules apply whatever the score.

**Reviewer.** engine/review.mjs. Reads a record against the rules and reports ERROR, WARN and INFO, with scores. Runs locally, no network.

**Social value (Trunk 6).** A First Do No Harm release gate for cognitive products, weighed against benefit. Network-oriented: how value and harm travel between parties.

**Primum non nocere.** First, do no harm. Medicine's rule, carried over to cognitive products with its counterweight, a risk-benefit judgement.

**Gate (G1–G14).** A Social value question that can pass or fail.

**Severity tier.** How serious a failing gate is: conflict > clearance > flow. A conflict-tier failure blocks regardless of benefit.

**Enforcement ladder.** How a protection is enforced, strongest first: physical_or_external > default_on > designed_in > switchable_off > opt_in > text_only > absent. For harms to others the last two fail.

**text_only.** A protection that exists only as words (terms, a warning) with nothing that enforces it.

**harm_falls_on.** On a failing Social value gate, the parties from G1 who bear that harm.

**Low-risk exits.** Answers (read_only, acts_in_world, public_data_only) that take a gate out up front when it cannot apply.

**Field_Values (Trunk 4).** Entity-oriented: what one party gets.

**Vasudhaiva Kutumbakam.** The world is one family. The network view behind Social value.

**Earth (Trunk 7).** What a product takes from, and leaves in, the ground everyone shares: energy, water, land, materials, air.

**Information commons (Trunk 8).** What a product does to what everyone can know and trust together.

**answers_digest.** A SHA-256 of the record (minus that line), so a reader can tell whether the answers changed after review.

**Known gaps (G-M).** Open and resolved weaknesses of the template itself, listed in the core.
