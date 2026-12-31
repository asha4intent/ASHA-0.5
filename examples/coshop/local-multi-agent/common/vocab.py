# ASHA 0.5.i.coshop.0.1 · common/vocab.py — the words the planner may use (planner INV-06)
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""A product type, budget or limit enters a plan only if it appears in the shopper's own words.
Words the planner cannot use are shown back to the shopper, never guessed."""
import re

TYPES = {
    "smart speaker": ["smart speaker", "speaker", "voice assistant"],
    "AI security camera": ["ai security camera", "security camera", "camera", "cam"],
    "smart thermostat": ["smart thermostat", "thermostat"],
    "robot vacuum": ["robot vacuum", "vacuum"],
    "smart lock": ["smart lock", "door lock", "lock"],
}
LIMITS = {
    "no_subscription": ["no subscription", "without a subscription", "without subscription", "no plan"],
    "works_offline": ["works offline", "offline", "on device", "on-device", "no cloud", "nothing leaves"],
    "no_account": ["no account", "without an account"],
    "no_recalls": ["no recalls", "no recall"],
    "updates_5y": ["5 years of updates", "five years of updates", "5 years updates"],
}
LIMIT_TEXT = {"no_subscription": "no subscription needed", "works_offline": "works offline (nothing leaves the home)",
              "no_account": "no account needed", "no_recalls": "no open recalls",
              "updates_5y": "at least 5 years of security updates"}
STOP = set("a an the for my our under below over with and or to of in on at home house new good cheap best "
           "please i we need want some one get buy that this is it its".split())


def _words(s):
    return re.findall(r"[a-z0-9\-]+", s.lower())


def match_type(need: str):
    """(type or None, unused words). Longest phrase wins."""
    low = " " + " ".join(_words(need)) + " "
    best = None
    for t, phrases in TYPES.items():
        for p in phrases:
            if f" {p} " in low and (best is None or len(p) > len(best[1])):
                best = (t, p)
    if best is None:
        return None, [w for w in _words(need) if w not in STOP]
    rest = low.replace(f" {best[1]} ", " ", 1)
    return best[0], [w for w in rest.split() if w not in STOP and not w.isdigit()]


def match_limit(text: str):
    low = " ".join(_words(text))
    for code, phrases in LIMITS.items():
        if any(p in low for p in phrases):
            return code
    return None
