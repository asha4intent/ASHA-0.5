# ASHA 0.5.i.coshop.0.1 · common/signing.py — Ed25519 per agent per run (INV-12)
# © 2026 Srinivasa M. Kasturi — Apache-2.0 — linkedin.com/in/skasturi · Excavated with AI
"""Every call between units is signed by the sender's own per-run key.

The signature covers run id, sender, receiver, route, sequence number, time and the
SHA-256 of the body. A receiver holds only public keys, so it can check but never forge.
"""
import base64
import hashlib
import json
import threading
import time

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)
from cryptography.hazmat.primitives import serialization

MAX_SKEW_S = 60  # a signed call older or newer than this is refused
REPLAY_WINDOW = 1024  # like IPsec anti-replay: parallel calls may arrive out of order, but never twice

H_RUN, H_FROM, H_TO, H_SEQ, H_TS, H_SIG = (
    "X-Coshop-Run", "X-Coshop-From", "X-Coshop-To", "X-Coshop-Seq", "X-Coshop-Ts", "X-Coshop-Sig")


def b64e(b: bytes) -> str:
    return base64.b64encode(b).decode("ascii")


def b64d(s: str) -> bytes:
    return base64.b64decode(s.encode("ascii"), validate=True)


def sha256_hex(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def canonical(obj) -> bytes:
    """One byte form for any JSON value: sorted keys, no spaces, UTF-8."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


class AgentKey:
    """One unit's private key for one run. Never written to disk by the unit."""

    def __init__(self, name: str, private: Ed25519PrivateKey):
        self.name = name
        self._sk = private
        # Sequence numbers start at the current time in ms, so a restarted unit keeps counting
        # upward and peers never mistake its new calls for replays (and old calls stay refused).
        self._seq = int(time.time() * 1000)
        self._lock = threading.Lock()

    @classmethod
    def generate(cls, name: str) -> "AgentKey":
        return cls(name, Ed25519PrivateKey.generate())

    @classmethod
    def from_file(cls, name: str, path: str) -> "AgentKey":
        """Read this unit's own key file (0600, written by `coshop up`). Only the unit itself calls this."""
        with open(path, "r", encoding="ascii") as f:
            return cls.from_b64(name, f.read().strip())

    @classmethod
    def from_b64(cls, name: str, raw_b64: str) -> "AgentKey":
        return cls(name, Ed25519PrivateKey.from_private_bytes(b64d(raw_b64)))

    def private_b64(self) -> str:
        return b64e(self._sk.private_bytes(serialization.Encoding.Raw,
                                           serialization.PrivateFormat.Raw,
                                           serialization.NoEncryption()))

    def public_b64(self) -> str:
        return b64e(self._sk.public_key().public_bytes(serialization.Encoding.Raw,
                                                       serialization.PublicFormat.Raw))

    def next_seq(self) -> int:
        with self._lock:
            self._seq += 1
            return self._seq

    def sign(self, data: bytes) -> str:
        return b64e(self._sk.sign(data))

    def sign_call(self, run_id: str, receiver: str, route: str, body: bytes) -> dict:
        seq = self.next_seq()
        ts = int(time.time())
        msg = call_message(run_id, self.name, receiver, route, seq, ts, body)
        return {H_RUN: run_id, H_FROM: self.name, H_TO: receiver, H_SEQ: str(seq),
                H_TS: str(ts), H_SIG: self.sign(msg)}


def call_message(run_id, sender, receiver, route, seq, ts, body: bytes) -> bytes:
    return canonical({"run": run_id, "from": sender, "to": receiver, "route": route,
                      "seq": int(seq), "ts": int(ts), "body_sha256": sha256_hex(body)})


class KeyRing:
    """Public keys of the run, and the last sequence number seen from each sender.

    check() returns (ok, sender, reason_code). Codes are short and stable so they can be
    logged without content.
    """

    def __init__(self, run_id: str, me: str, public_keys: dict):
        self.run_id = run_id
        self.me = me
        self._pub = {n: Ed25519PublicKey.from_public_bytes(b64d(k)) for n, k in public_keys.items()}
        self._last = {}          # highest sequence number seen per sender
        self._seen = {}          # numbers seen per sender inside the window
        self._revoked = set()
        self._lock = threading.Lock()

    def revoke(self, name: str):
        with self._lock:
            self._revoked.add(name)

    def known(self, name: str) -> bool:
        return name in self._pub and name not in self._revoked

    def check(self, headers, route: str, body: bytes, now=None):
        get = (lambda k: headers.get(k)) if hasattr(headers, "get") else None
        vals = [get(h) for h in (H_RUN, H_FROM, H_TO, H_SEQ, H_TS, H_SIG)]
        if any(v is None or v == "" for v in vals):
            return False, None, "unsigned"
        run, sender, to, seq_s, ts_s, sig = vals
        if run != self.run_id:
            return False, sender, "wrong_run"
        if to != self.me:
            return False, sender, "wrong_receiver"
        if sender not in self._pub:
            return False, sender, "unknown_sender"
        if sender in self._revoked:
            return False, sender, "revoked"
        try:
            seq, ts = int(seq_s), int(ts_s)
        except ValueError:
            return False, sender, "bad_header"
        now = int(time.time()) if now is None else now
        if abs(now - ts) > MAX_SKEW_S:
            return False, sender, "stale"
        try:
            self._pub[sender].verify(b64d(sig), call_message(run, sender, to, route, seq, ts, body))
        except (InvalidSignature, ValueError):
            return False, sender, "bad_signature"
        with self._lock:  # replay: each number once; anything older than the window is refused
            top = self._last.get(sender, 0)
            seen = self._seen.setdefault(sender, set())
            if seq <= top - REPLAY_WINDOW or seq in seen:
                return False, sender, "replay"
            seen.add(seq)
            if seq > top:
                self._last[sender] = seq
                floor = seq - REPLAY_WINDOW
                self._seen[sender] = {x for x in seen if x > floor}
        return True, sender, "ok"

    def verify_detached(self, sender: str, data: bytes, sig_b64: str) -> bool:
        if not self.known(sender):
            return False
        try:
            self._pub[sender].verify(b64d(sig_b64), data)
            return True
        except (InvalidSignature, ValueError):
            return False
