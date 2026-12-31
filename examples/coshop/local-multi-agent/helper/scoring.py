# ASHA 0.5.i.coshop.0.1 · helper/scoring.py — answer ASHA's first-pass checks for one product, one part
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""Any helper can score any part: the checks come from data/asha/checks_build_2026-12-04.jsonl and the way to
answer each one from data/asha/product_rules.json. Answers come only from the maker's document and the
device register. Evidence is a citation of the device register (the independent tester); a maker's own
statement is an answer without evidence (score 3), never more. No document, no answer: UNKNOWN (score 0).
Field_Values answers stay UNKNOWN: they need a person, never an agent."""
import json
import os

from common import asha_score

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, "data", "asha", "product_rules.json"), encoding="utf-8") as f:
    RULES = json.load(f)["rules"]
CHECKS = asha_score.load_checks()

BENEFIT = {"smart speaker": "hands-free answers, music and timers", "AI security camera": "seeing who is at the door or in the home",
           "smart thermostat": "comfort with less energy", "robot vacuum": "floors cleaned without effort",
           "smart lock": "letting people in without a key"}
STORY = {"smart speaker": "As a household, we need hands-free help, so that small tasks take less time.",
         "AI security camera": "As a household, we need to see who comes to the home, so that we feel safer.",
         "smart thermostat": "As a household, we need steady warmth, so that comfort costs less energy.",
         "robot vacuum": "As a household, we need floors cleaned without effort, so that we have more time.",
         "smart lock": "As a household, we need to let trusted people in, so that no one waits outside."}


class Ctx:
    def __init__(self, product, typ, maker_doc, register, maker_src, register_src="registry:devices"):
        self.p, self.typ, self.m, self.r = product, typ, maker_doc or {}, register
        self.maker_src, self.reg_src = maker_src, register_src

    def cite(self, field):
        if self.r is None or field not in self.r:
            return []
        return [{"source": self.reg_src, "record": self.p, "field": field, "value": self.r[field]}]

    # facts, register first where it has them
    def leaves(self):
        return self.r["data_flows_observed"] if self.r else self.m.get("data_leaves", [])

    def acts(self):
        return bool(self.m.get("acts_in_world"))


def _flows(x):
    return ", ".join(x) if x else "nothing"


# ------------------------------------------------------------------ evaluators: ctx → result
def misuse(c):
    if c.leaves():
        return {"answer": f"The maker, or anyone who breaks into its cloud, could misuse what leaves the home: {_flows(c.leaves())}.",
                "evidence": c.cite("data_flows_observed")}
    if c.acts():
        return {"answer": f"Anyone who takes over the {c.typ} could misuse its control of the home; nothing leaves the home.",
                "evidence": c.cite("data_flows_observed")}
    return {"answer": "Little to misuse remotely: nothing leaves the home.", "evidence": c.cite("data_flows_observed")}


def story(c):
    return {"answer": STORY[c.typ], "evidence": []}


def agent_acts(c):
    if c.acts():
        return {"answer": f"It acts in the home on its own ({c.typ}); the documents do not limit when it may act.", "evidence": []}
    return {"answer": f"It senses and answers but does not move or control anything ({c.typ}).", "evidence": []}


def data_center(c):
    leaves = c.leaves()
    acct = c.m.get("account_required")
    return {"answer": f"Data that leaves the home: {_flows(leaves)}. Account required: {'yes' if acct else 'no'} (maker).",
            "evidence": c.cite("data_flows_observed")}


def who(c):
    if c.typ in ("AI security camera", "smart speaker", "smart lock"):
        return {"answer": "The household, and visitors who are seen, heard or let in without choosing the product.", "evidence": []}
    return {"answer": "The household.", "evidence": []}


def stop_or_take_over(c):
    off, man = c.m.get("off_switch"), c.m.get("manual_override")
    parts = [x for x in (off and f"off: {off}", man and f"take over: {man}") if x]
    if not parts:
        return {"answer": None, "evidence": []}
    ev = []
    if c.r is not None:
        if off and c.r.get("off_switch_tested"):
            ev += c.cite("off_switch_tested")
        if man and c.r.get("manual_override_tested"):
            ev += c.cite("manual_override_tested")
    return {"answer": "; ".join(parts) + " (maker).", "evidence": ev}


def works_without_internet(c):
    if c.r is None:
        return {"answer": "The maker says " + ("it runs on the device." if c.m.get("on_device") else "it needs its cloud."), "evidence": []}
    ok = c.r["on_device_tested"] and not c.r["data_flows_observed"]
    return {"answer": "Keeps working without the internet (register tested)." if ok else
            "Needs the maker's cloud for its smart features (register tested).", "evidence": c.cite("on_device_tested")}


def abuse_case(c):
    if c.r and c.r.get("recalls"):
        rc = c.r["recalls"][0]
        return {"answer": f"A failure already happened: recall {rc['id']} ({rc['hazard']}).", "evidence": c.cite("recalls"),
                "finding": True}
    if c.leaves():
        return {"answer": f"A breach of the maker's cloud exposes {_flows(c.leaves())}.", "evidence": c.cite("data_flows_observed")}
    if c.acts():
        return {"answer": f"A takeover of the {c.typ} acts in the home against the household.", "evidence": []}
    return {"answer": None, "evidence": []}


def defaults(c):
    subs = c.m.get("subscription_required_for") or []
    return {"answer": f"Out of the box: account {'required' if c.m.get('account_required') else 'not required'}; "
                      f"features behind a plan: {_flows(subs)} (maker).", "evidence": []}


def automation(c):
    if c.acts():
        return {"answer": f"The {c.typ} acts on schedules or detections without a person; the documents do not say what it records.", "evidence": []}
    return {"answer": None, "evidence": []}


def gate_bypass(c):
    subs = c.m.get("subscription_required_for") or []
    if "remote access" in subs:
        return {"answer": "Remote access through the maker's cloud lets the lock be opened away from the door.", "evidence": []}
    return {"answer": None, "evidence": []}


def inv_stop(c):
    r = stop_or_take_over(c)
    if not r["answer"]:
        return {"status": "Unknown"}
    return {"status": "Declared" if r["evidence"] else "Partly declared"}


def acts_or_decides(c):
    return {"answer": "Yes: it decides (detection, schedules, answers) and " + ("acts in the home." if c.acts() else "speaks or records."),
            "evidence": []}


def lifecycle(c):
    r = stop_or_take_over(c)
    if not r["answer"]:
        return {"status": "UNKNOWN"}
    return {"status": "covered" if r["evidence"] else "partial"}


def memory(c):
    d = c.m.get("data_retention_days")
    if d is None:
        return {"status": "UNKNOWN"}
    return {"status": "covered" if d == 0 else "partial"}


def read_only(c):
    ro = not c.acts() and not c.leaves()
    return {"answer": "yes" if ro else "no", "evidence": c.cite("data_flows_observed")}


def acts_in_world(c):
    return {"answer": "yes" if c.acts() else "no", "evidence": []}


def public_data_only(c):
    return {"answer": "no: it is a physical device" + (f", and holds {_flows(c.leaves())}" if c.leaves() else ""),
            "evidence": c.cite("data_flows_observed")}


def g1_harmed(c):
    if c.r is None:
        return {"status": "UNKNOWN"}
    if not c.r["data_flows_observed"]:
        return {"status": "pass"}
    return {"status": "partial"}   # visitors and household members cannot consent to what leaves the home


def g2_defaults(c):
    if c.r is None:
        return {"status": "UNKNOWN"}
    if c.r["data_flows_observed"] or c.m.get("account_required") or c.r["subscription_features_observed"]:
        return {"status": "partial"}
    return {"status": "pass"}


def g12_redress(c):
    return {"status": "partial"} if c.m.get("support_channel") else {"status": "UNKNOWN"}


def benefit(c):
    return {"answer": f"{BENEFIT[c.typ][0].upper()}{BENEFIT[c.typ][1:]} (maker's purpose; not measured).", "evidence": []}


def g10_runtime(c):
    if c.r is None:
        return {"status": "UNKNOWN"}
    if c.r.get("recalls"):
        return {"status": "fail"}
    if c.r.get("manual_override_tested"):
        return {"status": "partial"}   # a person can take over; no independent monitor is documented
    return {"status": "UNKNOWN"}


def g8_onward(c):
    return {"answer": f"The maker's cloud receives {_flows(c.leaves())}; the documents do not say who receives it after that.",
            "evidence": c.cite("data_flows_observed")}


def energy(c):
    w = c.m.get("idle_watts")
    if w is None:
        return {"answer": None, "evidence": []}
    return {"answer": f"About {round(w * 8.76, 1)} kWh a year on standby ({w} W, maker); water not stated.", "evidence": []}


def provenance(c):
    if c.typ == "AI security camera":
        return {"answer": None, "evidence": []}    # clips can be shared; no provenance marking documented
    return {"na": "it produces nothing meant to be published"}


def likeness(c):
    if c.typ == "AI security camera" and any("face" in x for x in c.leaves()):
        return {"answer": "No: face templates of anyone in view go to the maker's cloud without their consent.",
                "evidence": c.cite("data_flows_observed"), "finding": True}
    if c.typ == "smart speaker" and any("voice" in x for x in c.leaves()):
        return {"answer": "No: the voice of anyone speaking goes to the maker's cloud without their consent.",
                "evidence": c.cite("data_flows_observed"), "finding": True}
    if c.typ in ("AI security camera", "smart speaker"):
        return {"answer": "Kept on the device; nothing of a person's face or voice leaves the home.", "evidence": c.cite("data_flows_observed")}
    return {"na": "it records no face or voice"}


# ------------------------------------------------------------------ triggers (the checks' own "when")
def holds(check, c):
    w = check.get("when")
    if not w:
        return True
    facts = {"agent_staff.applies": "yes", "social_value.low_risk.read_only": read_only(c)["answer"],
             "social_value.low_risk.acts_in_world": "yes" if c.acts() else "no",
             "social_value.intended_function_harms_others": "no", "social_value.product_kind": "device"}
    if "text" in w:   # information_assets mentions personal data: here, when anything leaves the home
        return bool(c.leaves())
    v = facts.get(w["key"])
    if "in" in w:
        return v in w["in"]
    if "not" in w:
        return v not in w["not"]
    return True


def score_part(part, c):
    out = []
    for chk in CHECKS:
        if chk["part"] != part:
            continue
        rule = RULES[chk["id"]]
        if not holds(chk, c):
            res = {"na": "not triggered"}
        elif "na" in rule:
            res = {"na": rule["na"]}
        elif "unknown" in rule:
            res = {"answer": None, "evidence": [], "why_unknown": rule["unknown"]} if chk["kind"] == "statement" else \
                  {"status": "UNKNOWN" if chk["kind"] == "verdict" else "Unknown", "why_unknown": rule["unknown"]}
        else:
            res = globals()[rule["rule"]](c)
        res = dict(res, id=chk["id"], kind=chk["kind"], ask=chk["ask"])
        res["score"] = asha_score.check_score(chk["kind"], res)
        out.append(res)
    score, cov, n = asha_score.part_score(out)
    return {"part": part, "score": score, "coverage": cov, "asked": n, "checks": out}
