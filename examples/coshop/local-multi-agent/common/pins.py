# ASHA 0.5.i.coshop.0.1 · common/pins.py — what admission checks before any unit starts (warden INV-02)
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""A unit's pin is the SHA-256 over its declaration, its own code, the shared code, and its data or
policy. pins.json is written by `coshop pin` and reviewed by Srinivasa M. Kasturi; the warden compares
the files on disk with it at every start and restart, so edited code never runs."""
import glob
import hashlib
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMMON = ["common/*.py"]
UNIT_FILES = {
    "warden": ["warden/*.py", "asha/warden.asha.md", "coshop", "page/serve.py", "page/coshop.html"],   # the dashboard runs in `coshop up`
    "log": ["log/*.py", "asha/log.asha.md"],
    "guardian": ["guardian/*.py", "policy/guardian.json", "asha/guardian.asha.md"],
    "feeds": ["feeds/serve.py", "data/feeds/feeds.json", "asha/feeds.asha.md"],
    "planner": ["planner/*.py", "asha/planner.asha.md", "data/sources/registry.json"],
    "fetcher": ["fetcher/*.py", "asha/fetcher.asha.md", "data/sources/registry.json", "policy/guardian.json"],
    "helper": ["helper/*.py", "asha/helper.asha.md"],
    "verifier": ["verifier/*.py", "asha/verifier.asha.md"],
}


def kind_of(unit: str) -> str:
    return "helper" if unit.startswith("helper-") else unit


def files_for(unit: str, root=ROOT):
    out = []
    for pat in COMMON + UNIT_FILES[kind_of(unit)]:
        out += sorted(glob.glob(os.path.join(root, pat)))
    # sorted by the forward-slash relative path, so the order (and the pin) is the same on Windows, macOS and Linux
    return sorted(set(out), key=lambda p: os.path.relpath(p, root).replace(os.sep, "/"))


def pin(unit: str, root=ROOT) -> str:
    h = hashlib.sha256()
    files = files_for(unit, root)
    if not files:
        raise FileNotFoundError(unit)
    for p in files:
        rel = os.path.relpath(p, root).replace(os.sep, "/")
        with open(p, "rb") as f:
            data = f.read()
        h.update(rel.encode() + b"\0" + hashlib.sha256(data).hexdigest().encode() + b"\n")
    return h.hexdigest()


def write_pins(root=ROOT, units=None):
    units = units or [u for u in UNIT_FILES if files_for(u, root)]
    pins = {u: pin(u, root) for u in units}
    with open(os.path.join(root, "pins.json"), "w", encoding="utf-8") as f:
        json.dump(pins, f, indent=1, sort_keys=True)
        f.write("\n")
    return pins


def read_pins(root=ROOT):
    with open(os.path.join(root, "pins.json"), encoding="utf-8") as f:
        return json.load(f)


def admitted(unit: str, root=ROOT) -> tuple:
    """(ok, reason). Missing pin, missing files or a mismatch all refuse."""
    try:
        want = read_pins(root).get(kind_of(unit))
    except (OSError, ValueError):
        return False, "no_pins_file"
    if not want:
        return False, "no_pin"
    try:
        got = pin(unit, root)
    except FileNotFoundError:
        return False, "no_files"
    return (True, "ok") if got == want else (False, "pin_mismatch")
