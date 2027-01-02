# ASHA 0.5.i.coshop.0.1 · common/events.py — hash-only, versioned, signed, chained events (INV-14)
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""An event may hold only codes, ids, numbers, hashes and times. Free text is refused.

Content (a product name, a price, a shopper's words) can never fit these patterns, because
every string field must match a short code pattern or a SHA-256 hex digest.
"""
import re
import uuid
from datetime import datetime, timezone

from .signing import AgentKey, canonical, sha256_hex

SCHEMA_V = 1
GENESIS = "0" * 64

_CODE = re.compile(r"^[a-z0-9][a-z0-9_.:\-]{0,47}$")      # e.g. verifier, could_not_check, code
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_\-]{0,47}$")      # e.g. run ids, chunk ids, source ids
_HEX = re.compile(r"^[0-9a-f]{64}$")
_TIME = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d{1,6})?(Z|[+-]\d{2}:\d{2})$")
_ROUTE = re.compile(r"^/[a-z0-9_/\-]{0,47}$")
_B64 = re.compile(r"^[A-Za-z0-9+/=]{80,100}$")

FIELDS = {
    # name: (kind, required)
    "v": ("int", True), "event_id": ("id", True), "seq": ("int", True), "run_id": ("id", True),
    "occurred_at": ("time", True), "agent": ("code", True), "agent_version": ("code", True),
    "event_type": ("code", True),
    "engine_requested": ("code", False), "engine_ran": ("code", False), "route": ("route", False),
    "peer": ("code", False), "body_sha256": ("hex", False), "body_len": ("int", False),
    "decision": ("code", False), "reason_code": ("code", False), "policy_version": ("code", False),
    "attempt": ("int", False), "avoid_list_len": ("int", False), "chunk_id": ("id", False),
    "claim_id": ("id", False), "source_id": ("id", False), "upstream_id": ("id", False),
    "kill_ms": ("int", False), "count": ("int", False), "fault_injected": ("bool", False),
    "prev_hash": ("hex", False), "sig": ("b64", False),
}

_CHECK = {"code": lambda v: isinstance(v, str) and bool(_CODE.match(v)),
          "id": lambda v: isinstance(v, str) and bool(_ID.match(v)),
          "hex": lambda v: isinstance(v, str) and bool(_HEX.match(v)),
          "time": lambda v: isinstance(v, str) and bool(_TIME.match(v)),
          "route": lambda v: isinstance(v, str) and bool(_ROUTE.match(v)),
          "b64": lambda v: isinstance(v, str) and bool(_B64.match(v)),
          "int": lambda v: isinstance(v, int) and not isinstance(v, bool) and 0 <= v < 2**53,
          "bool": lambda v: isinstance(v, bool)}


class ContentRefused(ValueError):
    """Raised when an event carries anything but allowed codes, ids, numbers and hashes."""


def validate(ev: dict, signed=False):
    for k in ev:
        if k not in FIELDS:
            raise ContentRefused(f"field_not_allowed:{k}")
    for k, (kind, req) in FIELDS.items():
        if k not in ev:
            if req or (signed and k == "sig"):
                raise ContentRefused(f"missing:{k}")
            continue
        if not _CHECK[kind](ev[k]):
            raise ContentRefused(f"bad_value:{k}")
    if ev["v"] != SCHEMA_V:
        raise ContentRefused("schema_version")


def now_rfc3339():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def make_event(key: AgentKey, run_id: str, agent_version: str, event_type: str, seq: int, **fields):
    ev = {"v": SCHEMA_V, "event_id": uuid.uuid4().hex, "seq": seq, "run_id": run_id,
          "occurred_at": now_rfc3339(), "agent": key.name, "agent_version": agent_version,
          "event_type": event_type}
    ev.update(fields)
    validate(ev)
    ev["sig"] = key.sign(signing_bytes(ev))
    validate(ev, signed=True)
    return ev


def body_fields(body: bytes) -> dict:
    """The only way a message body enters an event: its hash and length."""
    return {"body_sha256": sha256_hex(body), "body_len": len(body)}


def signing_bytes(ev: dict) -> bytes:
    return canonical({k: v for k, v in ev.items() if k not in ("sig", "prev_hash")})


def line_hash(line_obj: dict) -> str:
    return sha256_hex(canonical(line_obj))


# Fields the page may read through the log's /tail: every hash-only field (and prev_hash); not signatures.
TAIL_FIELDS = (set(FIELDS) | {"prev_hash"}) - {"sig"}
