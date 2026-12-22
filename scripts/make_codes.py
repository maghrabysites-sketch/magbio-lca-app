"""Create sign-in accounts.

Usage: python scripts/make_codes.py username:Full Name:ORG:role [...]
  e.g. python scripts/make_codes.py "jdoe:Jane Doe:EFB:admin"
Prints (1) the private list of usernames and first codes, and (2) a
Secrets block with hashes only for the host's secret settings.
Never commit either output.
"""
import secrets
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from magbio.auth import generate_code, hash_code  # noqa: E402

pepper = secrets.token_hex(16)
users = []
for arg in sys.argv[1:]:
    u, name, org, role = arg.split(":")
    users.append((u.lower(), name, org, role, generate_code()))
print("# PLAIN CODES - private; give each person only their own line")
for u, name, org, role, c in users:
    print(f"{name} ({org}, {role}) - username: {u} - first code: {c}")
print("\n# SECRETS BLOCK - hashes only; paste into .streamlit/secrets.toml on the host")
print("[access]")
print(f'pepper = "{pepper}"')
for u, name, org, role, c in users:
    print(f"\n[access.users.{u}]")
    print(f'name = "{name}"')
    print(f'org = "{org}"')
    print(f'role = "{role}"')
    print(f'hash = "{hash_code(u, c, pepper)}"')
