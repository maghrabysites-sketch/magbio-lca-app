"""Sign-in: one username and code per person.

The whole app is behind sign-in. Codes are never stored in plain text:
Secrets hold only salted SHA-256 hashes. Plain codes reach the owner
outside chat and outside the repository.

Roles: 'admin' (EFB team: every page incl. open issues and sources) and
'partner' (project pages; only own data once data entry opens).
Changing a code needs the persistent database (not connected yet), so
first codes stay until EFB issues new ones.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets as pysecrets

CODE_DIGITS = 6
MAX_FAILS = 5          # wrong tries per name before a lock
LOCK_MINUTES = 15      # lock length; protects the short codes


def generate_code() -> str:
    """A simple random 6-digit code, e.g. 482915."""
    return "".join(pysecrets.choice("0123456789") for _ in range(CODE_DIGITS))


def hash_code(username: str, code: str, pepper: str) -> str:
    return hashlib.sha256(f"{pepper}:{username.strip().lower()}:{code.strip().upper()}".encode()).hexdigest()


def _users(secrets: dict | None) -> tuple[str, dict]:
    acc = (secrets or {}).get("access", {}) if secrets else {}
    if not isinstance(acc, dict):
        return "", {}
    return str(acc.get("pepper", "")), {k: dict(v) for k, v in dict(acc.get("users", {}) or {}).items()}


def configured(secrets: dict | None) -> bool:
    pepper, users = _users(secrets)
    return bool(pepper and users)


def _clean_code(code: str) -> str:
    """Keep only the 6 digits, whatever else was typed or pasted around them."""
    import re
    flat = (code or "").replace(" ", "")
    m = re.search(r"(?<!\d)\d{6}(?!\d)", flat)
    return m.group(0) if m else flat.strip().upper()


def verify(username: str, code: str, secrets: dict | None) -> dict | None:
    """Return {'username', 'name', 'org', 'role'} or None."""
    pepper, users = _users(secrets)
    u = (username or "").strip().lower()
    if not pepper or u not in users or not code:
        return None
    rec = users[u]
    if hmac.compare_digest(hash_code(u, _clean_code(code), pepper), str(rec.get("hash", ""))):
        return {"username": u, "name": rec.get("name", u), "org": rec.get("org", ""), "role": rec.get("role", "partner")}
    return None
