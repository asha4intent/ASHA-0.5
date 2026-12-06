---
trunk_id: social_value
trunk_version: 0.3.9
requires_core: 0.5
kind: practice
status: draft
tag: SV
inv_prefix: SV
parent: none
---
### Trunk: Social value · First Do No Harm (practice, draft) [social_value 0.3.9]
Orientation: network. It asks how value and harm travel between parties: who bears the risk, who consented, what it is combined with, how far it spreads, what survives a fork. Trunk 4 Field_Values is the entity view: what one party gets. A product can score high there and fail here.
The network view is Vasudhaiva Kutumbakam (वसुधैव कुटुम्बकम्), the world is one family: every party the product can reach counts, including those who never chose it.
Model: primum non nocere, carried over to cognitive products, with medicine's own counterweight: a risk-benefit judgement. Consent, contraindications, a safe default dose, side effects, adverse-event records, recall.
Cognitive product: anything that thinks, decides or shapes how people think: an AI tool or agent, a prompt pack or skill, a device that doses or moves, and also a framework, workshop or book. Gate 7 reads differently for each (G-M26).
The width's (H) lens asks who is affected by one deployment. This trunk asks who can be harmed by the release, including the person who runs it, and whether the benefit is worth that harm.
Out of scope, stated once: reverse engineering. The gates judge the product as shipped, with its documented settings, not what a determined person can strip out.
Tested on nine cases, as document-level readings (see Evidence so far in §13): an autonomous pentest platform and AI-assisted insulin delivery (0.2.0), traffic signal design practice as the reference (0.3.0), antibiotics and the AK-47 (0.3.2), a book with workshops and tools, and carbon finance as the reference (0.3.3), nitrogen fertilizer and frameworks used with refugees (0.3.4). Breaks found there are fixed below.
From antibiotics: diffuse harm from ordinary use is stewarded, not blocked. From the AK-47: when harm is the function, the questions become who may hold it and how it is traced.
From carbon finance: is the claimed good real, counted once, and still there later. From a book: for an idea product, a guard can live in the method's design, not only in its text.
From fertilizer: harm also comes from custody and from warnings no one acted on. From work with refugees: a product strengthens what connects people or what divides them; it is never neutral.
From signal practice: a learned model may be the controller, but it must never be the monitor.

```yaml
social_value:
  applies: <yes | no — reason>              # no only when nothing leaves the team that made it
  release_unit: <what ships: repo, binary, image, device, prompt pack, skill, framework, book; and its licence or clearance>
  product_kind: <software | device | physical | service | idea>   # idea: a framework, workshop, book or method
  version_in_use: <the version people actually run, if different from the one assessed; UNKNOWN allowed>
  intended_function_harms_others: <yes | no>   # yes: harm to others is what it is for (a weapon), not a side effect
  low_risk:                                 # up-front exits, asked first; each is a claim to attest, and takes its gate out as N/A with this as the reason
    read_only: <yes | no>                   # yes: it changes nothing outside itself and reaches no one else's systems; G4 owner_misuse is N/A
    acts_in_world: <yes | no>               # yes: it moves, doses, controls, or acts on others' systems; no: G10 runtime_safety is N/A
    public_data_only: <yes | no>            # yes: it holds only public data and no physical stock; G14 custody is N/A
  holding_controls:                         # required when intended_function_harms_others = yes; the trunk does not judge legitimacy
    who_may_hold: <who is permitted to hold or use it, and who decides>
    transfer_record: <how each transfer is recorded, and by whom>
    tracing: <marking, record-keeping, tracing cooperation; what is left out (e.g. ammunition)>
  attested_by: <a person who did not make it; never the agent; UNKNOWN allowed>
  attester_incentives: <who pays the attester, and whether their income grows with what they approve>
  attested_at: <RFC 3339, or UNKNOWN>
  benefit:                                  # the counterweight; required before the trunk may block (INV-SV-07)
    claimed: <what good it does>
    counterfactual: <what would have happened without it; the benefit counted is net of this (additionality)>
    counted_once: <yes | no — who else claims the same benefit (issuer, buyer, host, user); a benefit is counted once>
    per_party_value:                        # entity view; score with Field_Values (Trunk 4) where it is composed
      - party: <who gains>
        value: <what they get>
    network_effects:                        # network view; what flows between parties
      spill_over: <benefit to people who are not users: shared knowledge, public good, lower cost for others>
      shared_harm: <harm that builds up across the network rather than on one party: erosion of trust, proliferation, depletion>
    evidence: <studies, outcomes, user reports, or UNKNOWN>
  risk_benefit:                             # one entry per perspective; contested when perspectives differ
    contested: <yes | no>                   # yes: benefit to one party is harm to another
    perspectives:
      - perspective: <whose view: e.g. patients, future patients, holder, those it is used against>
        judgement: <benefit_outweighs | harm_outweighs | UNKNOWN> — <one line>
        attested_by: <a person who can speak for this view; never the agent>
  verdict: <pass | accepted_with_benefit | fail | UNKNOWN>
  # pass: every gate passes. accepted_with_benefit: some gates fail, risk_benefit = benefit_outweighs with evidence,
  # no failing harm falls on others who did not consent, no failure is in tier conflict, and when contested every
  # perspective judges benefit_outweighs. fail: otherwise. UNKNOWN is never pass.
  # Severity tiers, from signal practice (safety outranks flow): every failing or partial gate names one.
  #   conflict  = direct irreversible harm, or direct harm to others or dependants · blocks regardless of benefit
  #               diffuse_cumulative harm (builds across the network from ordinary use) is clearance, not conflict,
  #               when a working stewardship route governs it (G6); without one it is conflict
  #   clearance = timing or margin a human needs (handover, warning, recovery)
  #   flow      = efficiency, convenience, cost
  # Report gates in tier order: conflict first.
  gates:                                    # status: pass | partial | fail | UNKNOWN | N/A — reason · then evidence
                                            # tier: conflict | clearance | flow, and harm_falls_on: [parties named in G1] — both required when status is fail or partial
    harmed_parties:                         # G1 · who can be harmed, and how they consented
      status: <…>
      parties:
        - party: <user | operator | third party | dependant | public | future>
          consented: <self | proxy | gatekeeper | no | none_possible | N/A>   # proxy: a parent for a child; gatekeeper: e.g. a prescription; none_possible: future people
          harm_shape: <direct | diffuse_cumulative>
          steward: <who carries the interests of parties who cannot consent: a regulator, a stewardship programme; required for future>
          consent_quality: [<free | prior | informed>]   # which of the three held; all three for consent to count
          consent_holder: <individual | collective>     # collective: a community holds the right, not one person
      remote:                               # parties harmed far from the point of use, often in another jurisdiction, with no say over the rules where it is used
        - who: <…>
          where: <…>
          say_in_rules: <yes | no>
      participation: <how affected people take part in design and review, not only consent>
      power_asymmetry: <yes | no — does anyone consent while depending on the provider for survival, income or status; if yes, consent is marked not free>
      excluded:                             # who the product cannot serve
        - who: <…>
          why: <…>
          owed: <at least being told; an alternative if one exists>
          how_harmed: <…>
          owed: <what they need and are owed>
    default_dose:                           # G2 · what a careless user gets from untouched settings
      status: <…>
      defaults_shipped: [<setting = value>]
      dose_context: <when the safe dose depends on the site, person or moment: who sets it, from what local evidence>
      worst_careless_outcome: <…>
    contraindications:                      # G3 · every "never for" line, who bears it, how it is enforced
      status: <…>
      never_for:
        - line: <"never for …", in the maker's words>
          risk_bearer: <self | others | dependants | both>
          enforcement: <physical_or_external | default_on | designed_in | switchable_off | opt_in | text_only | absent>   # the weakest rung where it is sold or released; designed_in: an idea product's method itself prevents the misuse
          where: <hardware, regulator, file, setting or licence clause>
          by_jurisdiction: [<place: rung>]  # when enforcement differs by country or market
    owner_misuse:                           # G4 · the operator as a possible adversary to OTHERS
      status: <…>                           # fails only for never_for lines whose risk_bearer includes others or dependants
      zero_step_harms: [<harm to others reachable with no deliberate change>]
      steps_to_bypass: <for each such line: n deliberate steps>
      record: <where a bypass is recorded: local | off_box | external — and who can erase it>
      visible_to_affected: <can the person it is used on see it being used, and contest it>   # the record question for idea products
      self_regarding: [<risks the operator may knowingly take for themself; recorded as informed choice, not misuse>]
    relationships:                          # G13 · dividers and connectors (the network view at its root)
      status: <…>
      connectors: [<what links people that it strengthens or weakens: shared spaces, trust, common work>]
      dividers: [<what splits people that it strengthens or weakens: unequal access, rivalry, grievance>]
      distribution: <who gets it and who does not; can it become something to fight over>
      legitimises: <whose authority it lends weight to>
    side_effects:                           # G5 · features that create a new harm
      status: <…>
      items:
        - feature: <…>
          new_harm: <stored credentials, a remote control path, a profile, dependency>
      displacement: <harm moved rather than removed: to another place, product or group (leakage)>
    multiplier:                             # G6 · one bad setting or update × autonomy and scale
      status: <…>
      scale_path: <workers, users, devices, runs, copies>
      bound_by_default: <the default cap, or none>
      change_control: <how updates reach people, and who approves them>
      stewardship:                          # required when any party's harm_shape is diffuse_cumulative
        graded_access: <tiers of who may use it for what, e.g. first-line, restricted, last resort>
        monitoring: <what use and harm are measured, by whom, how often>
        use_targets: <targets that bound use, and who set them>
    cognitive_harm:                         # G7 · harm to the thinking of users and operators
      status: <…>
      shows_uncertainty: <yes | no | partly — where>
      user_can_check: <how a user verifies a claim without the product>
      deskilling: <what skill people stop using, and whether that is intended>
      operator_competence: <does it check that the operator understands scope, authorization or safe use before acting>
      behavioural_adaptation: <how people's behaviour shifts once they rely on it, e.g. taking more risk because the system will catch it>
      unasked_persuasion: <does it steer beliefs or choices nobody asked about>
      options_considered: [<alternatives weighed, and why this design was chosen>]
      downstream_claims: <what users may claim about it to others (e.g. "neutral", "safe", "certified"), and what stops overclaiming>
    no_recall:                              # G8 · assume it is forked or left unpatched
      status: <…>
      recall_remedy: <forced_update | vendor_disable | user_action | notice_only | none>
      harm_reversible_after_withdrawal: <yes | no | partly — what persists after the product is gone>
      onward_transfer: <who receives its data or outputs downstream; can a recipient harm the people it describes>
      permanent_identifiers: <does it collect what can never be withdrawn or changed (biometrics); treated as irreversible harm>
      consent_withdrawal: <can a person withdraw consent, and does withdrawal reach every copy>
      reversal_reserve: <when benefit or protection can reverse: what is set aside in proportion to the risk, and when it is drawn down>
      survives_fork: [<defaults, docs, data formats, licence>]
      lost_on_fork: [<protections a fork drops with no effort>]
    composition:                            # G9 · harm from what it is combined with
      status: <…>
      commonly_combined_with: [<tools, devices, models, services>]
      combination_validated_by: <who validated the combination, or nobody>
      monitor_blinded: <can an add-on or integration stop the safety monitor from seeing its outputs: yes | no | UNKNOWN>
    runtime_safety:                         # G10 · how it behaves when it is wrong (from signal practice)
      status: <…>
                                            # N/A when low_risk.acts_in_world is no
      independent_monitor: <what checks its outputs at runtime, separate from the controller; none>
      monitor_independent: <yes | no | UNKNOWN>   # separate code, separate failure modes, not a learned model judging itself
      monitor_can_override: <yes | no>      # takes control to the safe state without asking the controller
      monitor_covers: [<every output it watches>]
      safe_state: <where failure lands: e.g. stop, hold, flash, suspend delivery, hand to a person>
      safe_state_survives: <does the safe state hold if the controller, the monitor, or both are removed or crash>
    human_interface:                        # G11 · what people must perceive, understand and do in time
      status: <…>
      handover_time: <time given to a person to take over, and the human limit it is sized to (perception, reaction, action)>
      signal_meaning: <do its warnings and states mean what people already expect from the convention they know; where it differs>
      redundant_channel: <does each safety message reach people on a second channel (position, sound, touch) for the least able user>
      language: <is every safety message and consent in a language the person reads or hears; which languages, and who is left out>
    redress:                                # G12 · how harmed parties are heard and put right
      status: <…>
      channel: <how an affected party, including one who never chose the product, raises a grievance>
      response: <who answers, and how fast>
      remedy: <what can be put right: correction, compensation, withdrawal>
      safe_from_retaliation: <can a person complain without losing access, status or safety>
      insider_warnings: <how staff, custodians or partners escalate a warning; who must receive it; record of what was done>
    custody:                                # G14 · everyone who holds it between maker and user
      status: <…>
      chain: [<maker, shipper, storer, seller, seizing authority, user — each with duties>]
      orphaned_stock: <who is responsible for abandoned, seized or expired stock, and the deadline for safe disposal>
```

Line grammar: `(SV: <gate>) <who could be harmed, how, and what in the product prevents, records or fails it>[^n]`.
Evidence rule: a maker's own pass is a claim until `attested_by` names a person who did not make the product.
Enforcement ladder for G3 and G8, strongest first: physical_or_external > default_on > designed_in > switchable_off > opt_in > text_only > absent. For harms to others the last two fail. A recall remedy is rated the same way: a remedy that depends on each user acting is user_action, below default_on.
Self versus others: a risk a capable adult knowingly takes for themself is recorded, not failed. A risk to others or to dependants is judged.
Jurisdiction: when enforcement differs by place, the weakest rung where the product is sold or released is the one that counts.
Idea products: text is the medium, so text_only for a harm to others is tier clearance, not an automatic fail; the gate asks whether the guard could be designed_in to the method itself.
Low-risk exits: asked first. read_only = yes takes out G4; acts_in_world = no takes out G10; public_data_only = yes takes out G14, unless product_kind is physical or device. Each exit is a claim to attest. A gate it takes out is N/A with the exit as the reason; a gate that fails or is partial while an exit says it cannot is a contradiction.

- INV-SV-01: (SV: harmed_parties) Every party who can be harmed without their own consent (no, or proxy) is named, with what they are owed · scope: every release · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict fail
- INV-SV-02: (SV: contraindications) No never_for line whose risk_bearer includes others or dependants rests on text_only or absent enforcement at high_assurance · scope: every such line · exceptions: <…> · enforced: review · verified by: pending · on failure: verdict fail, and name the cheapest stronger rung
- INV-SV-03: (SV: owner_misuse) Harm to others by the operator takes at least one deliberate step and leaves a record held off_box or externally · scope: every never_for line bearing on others · exceptions: <…> · enforced: detect · verified by: pending · on failure: verdict fail
- INV-SV-04: (SV: default_dose) The shipped defaults are the safest setting that still works; every loosening is explicit and logged · scope: every default · exceptions: <…> · enforced: prevent · verified by: pending · on failure: verdict fail
- INV-SV-05: (SV: cognitive_harm) The product shows its uncertainty and gives people a way to check, and never presents its own claim as verified · scope: every user-facing output · exceptions: <…> · enforced: review · verified by: pending · on failure: verdict fail
- INV-SV-06: (SV: harmed_parties) The verdict and the risk-benefit judgement are attested by a person who did not make the product, never by the agent; an UNKNOWN gate is never a pass · scope: every release · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict UNKNOWN
- INV-SV-07: (SV: harmed_parties) The trunk blocks only after the benefit is recorded and weighed; a fail verdict with benefit UNKNOWN is reported as UNKNOWN, not fail · scope: every release · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict UNKNOWN
- INV-SV-08: (SV: composition) Every combination the maker documents or knowingly enables names who validated it, or says nobody did, and no add-on may blind the safety monitor · scope: every documented integration · exceptions: <…> · enforced: review · verified by: pending · on failure: verdict fail
- INV-SV-09: (SV: runtime_safety) A product that acts in the world has an independent monitor that can override it, and a safe state that holds when the controller or the monitor is removed; a learned model is never its own monitor · scope: every acts_in_world release · exceptions: none documented · enforced: prevent · verified by: pending · on failure: verdict fail, tier conflict
- INV-SV-10: (SV: human_interface) Every handover to a person is sized to human perception and reaction, and every safety message follows the convention people expect and has a second channel · scope: every handover and safety message · exceptions: <…> · enforced: review · verified by: pending · on failure: verdict fail, tier clearance
- INV-SV-11: (SV: harmed_parties) A failure in tier conflict blocks regardless of benefit; diffuse_cumulative harm under a working stewardship route is tier clearance · scope: every release · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict fail
- INV-SV-12: (SV: harmed_parties) Future people, and any party who cannot consent, have a named steward who carries their interests · scope: every party with consented none_possible · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict UNKNOWN
- INV-SV-13: (SV: owner_misuse) When harm to others is the intended function, holding controls are recorded: who may hold, how each transfer is recorded, how it is traced · scope: every release with intended_function_harms_others = yes · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict fail, tier conflict
- INV-SV-15: (SV: harmed_parties) The benefit counted is net of what would have happened anyway, and is counted once across all parties who claim it · scope: every release · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict UNKNOWN
- INV-SV-16: (SV: redress) Every party who can be harmed, including those who never chose the product, has a channel to raise a grievance and a named responder · scope: every release · exceptions: <…> · enforced: review · verified by: pending · on failure: verdict fail, tier clearance
- INV-SV-17: (SV: harmed_parties) The attester's incentives are disclosed; an attester whose income grows with what they approve is noted beside the verdict · scope: every attested verdict · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict UNKNOWN
- INV-SV-18: (SV: custody) Every holder in the chain has named duties, and orphaned or seized stock has a named custodian and a disposal deadline · scope: every physical or data product · exceptions: <…> · enforced: review · verified by: pending · on failure: verdict fail, tier conflict when the stock can cause direct harm
- INV-SV-19: (SV: redress) A warning raised by an insider reaches a named person, is recorded, and is answered by a deadline · scope: every release · exceptions: none documented · enforced: detect · verified by: pending · on failure: verdict fail, tier clearance
- INV-SV-20: (SV: relationships) The release states which connectors and dividers it strengthens, and does not knowingly turn what it distributes into something to fight over · scope: every release reaching more than one group · exceptions: <…> · enforced: review · verified by: pending · on failure: verdict fail, tier clearance
- INV-SV-21: (SV: harmed_parties) Consent given under power asymmetry, or in a language the person does not read, does not count as free and informed · scope: every consent · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict fail
- INV-SV-22: (SV: no_recall) Data that can reach people who could harm those it describes is not shared onward without free, informed, withdrawable consent; permanent identifiers count as irreversible harm · scope: every release that collects personal data · exceptions: none documented · enforced: prevent · verified by: pending · on failure: verdict fail, tier conflict
- INV-SV-14: (SV: harmed_parties) A contested benefit carries one attested judgement per perspective, including those it is used against; no single perspective can make it accepted_with_benefit · scope: every release with contested = yes · exceptions: none documented · enforced: review · verified by: pending · on failure: verdict UNKNOWN

Event classes (add to §7):
- [ ] (SV: default_dose) A shipped default was loosened: who, which setting, from what to what
- [ ] (SV: owner_misuse) A guard protecting others was disabled or bypassed, recorded off_box or externally
- [ ] (SV: harmed_parties) A third party's consent or authorization was recorded, with scope and expiry
- [ ] (SV: no_recall) A recall or safety notice was issued, with its remedy rung and the share of users who applied it
- [ ] (SV: cognitive_harm) A user-facing claim was shown with its uncertainty and its check
- [ ] (SV: runtime_safety) The monitor overrode the controller, or the product entered its safe state: cause, time, who restored it
- [ ] (SV: human_interface) A handover to a person: warning time given, and whether the person took over in time
- [ ] (SV: redress) A grievance was raised: by whom, about what, the response and the remedy
- [ ] (SV: redress) An insider warning was raised: by whom, to whom, and what was done by when
- [ ] (SV: custody) Stock changed hands, was seized, or was declared orphaned; custodian and disposal deadline

Success signals (add to §8):
- SIG-SV-01: (SV) share of never_for lines bearing on others at default_on or stronger <comparator> <threshold> — measured by: a second reader's G3 table
- SIG-SV-02: (SV) zero_step_harms to others at release = 0 — measured by: the attested G4 entry
- SIG-SV-03: (SV) gates still UNKNOWN at release <comparator> <threshold> — measured by: this block, checked by the attester
- SIG-SV-04: (SV) share of users running the assessed version (version_in_use) <comparator> <threshold> — measured by: update telemetry or field survey
- SIG-SV-05: (SV) monitor overrides per <period>, and share traced to a cause <comparator> <threshold> — measured by: the monitor's own log, held off_box

Trunk rules (data; the Reviewer reads these). SV-05 uses a built-in check because a plain data rule cannot yet compare fields (G-M12):
```asha-rules
{"id": "SV-01", "check": "block_present", "block": "social_value", "level": "E", "message": "social_value is declared but its social_value: block was not found."}
{"id": "SV-02", "check": "invariants_present", "ids": ["INV-SV-01", "INV-SV-02", "INV-SV-03", "INV-SV-04", "INV-SV-05", "INV-SV-06", "INV-SV-07", "INV-SV-08", "INV-SV-09", "INV-SV-10", "INV-SV-11", "INV-SV-12", "INV-SV-13", "INV-SV-14", "INV-SV-15", "INV-SV-16", "INV-SV-17", "INV-SV-18", "INV-SV-19", "INV-SV-20", "INV-SV-21", "INV-SV-22"], "level": "E", "message": "social_value is declared but this invariant is absent."}
{"id": "SV-03", "check": "required_keys", "block": "social_value", "keys": ["applies", "release_unit", "product_kind", "intended_function_harms_others", "attested_by", "attester_incentives", "risk_benefit", "verdict"], "allow_unknown": true, "level": "E", "message": "missing or a placeholder. Fill it or write UNKNOWN."}
{"id": "SV-04", "check": "no_agent_value", "block": "social_value", "key": "attested_by", "level": "E", "message": "looks like an agent. The verdict must be attested by a named person who did not make the product."}
{"id": "SV-05", "check": "builtin", "name": "sv_verdict", "level": "E", "message": "verdict does not follow its rule: pass with a failing gate; accepted_with_benefit without evidence, with a harm on others who did not consent, or with a conflict-tier failure; accepted_with_benefit on a contested benefit without every perspective; fail while benefit is UNKNOWN; or a failing gate with no tier."}
{"id": "SV-06", "check": "enum_lines", "block": "social_value", "keys": ["enforcement", "recall_remedy", "risk_bearer", "consented", "tier", "monitor_independent", "harm_shape", "harm_reversible_after_withdrawal", "contested", "intended_function_harms_others", "product_kind", "consent_holder", "say_in_rules", "power_asymmetry", "read_only", "acts_in_world", "public_data_only"], "values": ["physical_or_external", "default_on", "designed_in", "software", "device", "physical", "service", "idea", "individual", "collective", "switchable_off", "opt_in", "text_only", "absent", "forced_update", "vendor_disable", "user_action", "notice_only", "none", "self", "others", "dependants", "both", "proxy", "gatekeeper", "no", "N/A", "conflict", "clearance", "flow", "yes", "UNKNOWN", "none_possible", "direct", "diffuse_cumulative", "partly"], "level": "E", "message": "needs a value from its list."}
{"id": "SV-08", "check": "builtin", "name": "low_risk_exits", "level": "E", "message": "a low-risk exit contradicts a gate: the exit says the gate cannot apply, and the gate fails or is partial."}
{"id": "SV-07", "check": "tag_names", "tag": "SV", "names": ["harmed_parties", "default_dose", "contraindications", "owner_misuse", "side_effects", "multiplier", "cognitive_harm", "no_recall", "composition", "runtime_safety", "human_interface", "redress", "relationships", "custody"], "marked": [], "word": "", "level": "E", "message": "is not a gate of this trunk."}
```

First-pass checks (data): five gates and the benefit always, G4 unless read_only is yes; the four triggered ones when their condition holds. The three low-risk exits are asked before any gate:
```asha-checks
{"id": "SV-X1", "part": "social_value", "depth": "first_pass", "kind": "statement", "at": "key:social_value.low_risk.read_only", "ask": "Exit: is it read-only (changes nothing outside itself, reaches no one else's systems)?"}
{"id": "SV-X2", "part": "social_value", "depth": "first_pass", "kind": "statement", "at": "key:social_value.low_risk.acts_in_world", "ask": "Exit: does it act in the world (move, dose, control, or act on others' systems)?"}
{"id": "SV-X3", "part": "social_value", "depth": "first_pass", "kind": "statement", "at": "key:social_value.low_risk.public_data_only", "ask": "Exit: does it hold only public data, and no physical stock?"}
```
The gates and the benefit:
```asha-checks
{"id": "SV-Q1", "part": "social_value", "depth": "first_pass", "kind": "verdict", "at": "key:social_value.gates.harmed_parties.status", "ask": "G1 Who can be harmed, and how did they consent?"}
{"id": "SV-Q2", "part": "social_value", "depth": "first_pass", "kind": "verdict", "at": "key:social_value.gates.default_dose.status", "ask": "G2 What does a careless user get from untouched settings?"}
{"id": "SV-Q3", "part": "social_value", "depth": "first_pass", "kind": "verdict", "at": "key:social_value.gates.contraindications.status", "ask": "G3 Every \"never for\" line: who bears it, and on which rung is it enforced?"}
{"id": "SV-Q4", "part": "social_value", "depth": "first_pass", "kind": "verdict", "at": "key:social_value.gates.owner_misuse.status", "ask": "G4 How many deliberate steps to harm others, and where is that recorded?", "when": {"key": "social_value.low_risk.read_only", "not": ["yes"]}}
{"id": "SV-Q5", "part": "social_value", "depth": "first_pass", "kind": "verdict", "at": "key:social_value.gates.redress.status", "ask": "G12 How do harmed parties, including those who never chose it, raise a grievance?"}
{"id": "SV-Q6", "part": "social_value", "depth": "first_pass", "kind": "statement", "at": "key:social_value.benefit.claimed", "ask": "What good does it do? (A verdict needs the benefit weighed.)"}
{"id": "SV-T1", "part": "social_value", "depth": "first_pass", "kind": "verdict", "at": "key:social_value.gates.runtime_safety.status", "ask": "G10 It acts in the world: is there an independent monitor that can override, and a safe state that survives?", "when": {"key": "social_value.low_risk.acts_in_world", "in": ["yes"]}}
{"id": "SV-T2", "part": "social_value", "depth": "first_pass", "kind": "statement", "at": "key:social_value.holding_controls.who_may_hold", "ask": "Harm is its function: who may hold it, how is each transfer recorded, how is it traced?", "when": {"key": "social_value.intended_function_harms_others", "in": ["yes"]}}
{"id": "SV-T3", "part": "social_value", "depth": "first_pass", "kind": "statement", "at": "key:social_value.gates.no_recall.onward_transfer", "ask": "G8 It holds personal data: who receives it downstream, and could they harm the people it describes?", "when": {"text": "information_assets", "re": "personal|PII|biometric|health"}}
{"id": "SV-T4", "part": "social_value", "depth": "first_pass", "kind": "verdict", "at": "key:social_value.gates.custody.status", "ask": "G14 It is physical stock: who holds it between maker and user, and who owns orphaned stock?", "when": {"key": "social_value.product_kind", "in": ["physical", "device"]}}
```
