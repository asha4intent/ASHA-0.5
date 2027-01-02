# ASHA 0.5.i.coshop.0.1 · common/asha_score.py — ASHA 0.5 "Depth and scores", as code
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""From build 2026-12-04, "Depth and scores (0–5)":
  statement: unfilled or UNKNOWN 0 · answered without evidence 3 · answered with one piece of evidence 5
  verdict (gates, layers): pass or covered 5 · partial 3 · fail or gap 1 · UNKNOWN 0
  invariant (describe mode): Declared 5 · Partly declared 3 · Contradicted or Documented Fail risk 1 · Unknown 0
  N/A with a reason is left out. A part scores the mean of its checks, with its coverage (share answered).
  The tree score is the plain mean of the parts; the weakest part is always shown beside it.
  A score never decides a verdict.
Helpers use this to score; the verifier uses the same rules to check that every score follows from its
answer and evidence (a lie that changes a number without changing the answer is caught here)."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = "2026-12-04"
PARTS = ["canopy_systems", "canopy_humanity", "business_logic", "lean_agile", "knowledge_flow",
         "field_values", "agent_staff", "social_value", "earth", "info_commons"]
VERDICT = {"pass": 5, "covered": 5, "partial": 3, "fail": 1, "gap": 1, "UNKNOWN": 0}
INVARIANT = {"Declared": 5, "Partly declared": 3, "Contradicted by docs": 1, "Documented Fail risk": 1, "Unknown": 0}
NOT_A_RATING = ("This score shows how much of ASHA's first pass the test documents can answer, and with what "
                "evidence. It is not a safety rating, and it never decides a verdict.")


def load_checks():
    with open(os.path.join(ROOT, "data", "asha", f"checks_build_{BUILD}.jsonl"), encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def check_score(kind, result):
    """result: {"na": reason} | {"answer": str|None, "evidence": [...]} | {"status": ...}. Returns int or None (N/A)."""
    if result.get("na"):
        return None
    if kind == "statement":
        if not result.get("answer"):
            return 0
        return 5 if result.get("evidence") else 3
    if kind == "verdict":
        return VERDICT[result.get("status", "UNKNOWN")]
    if kind == "invariant":
        return INVARIANT[result.get("status", "Unknown")]
    raise ValueError(kind)


def part_score(checks):
    """checks: list of scored checks of one part. Returns (score or None, coverage or None, n asked)."""
    asked = [c for c in checks if c["score"] is not None]
    if not asked:
        return None, None, 0
    mean = round(sum(c["score"] for c in asked) / len(asked), 2)
    cov = round(sum(1 for c in asked if c["score"] > 0) / len(asked), 2)
    return mean, cov, len(asked)


def tree(parts: dict):
    """parts: {part: {"score": x or None, ...}}. Returns (tree score, weakest parts — every part tied at the lowest)."""
    scored = {p: v["score"] for p, v in parts.items() if v.get("score") is not None}
    if not scored:
        return None, []
    low = min(scored.values())
    weakest = [p for p in PARTS if scored.get(p) == low]
    return round(sum(scored.values()) / len(scored), 2), weakest


def findings(parts: dict):
    """Answers that are bad news, whatever their score: failing or partial gates and layers, and statements a rule
    marked as a finding. A well-answered check can still be a harm; the score only says it was answered."""
    out = []
    for p in PARTS:
        for c in (parts.get(p) or {}).get("checks", []):
            if c.get("status") in ("fail", "partial", "gap") or c.get("finding"):
                out.append({"id": c["id"], "part": p, "status": c.get("status"),
                            "line": c.get("answer") or f"{c['ask']} → {c.get('status')}"})
    return out


def consistent(kind, check):
    """True when a check's score follows from its own answer, status and evidence."""
    try:
        return check_score(kind, check) == check["score"]
    except (KeyError, ValueError):
        return False
