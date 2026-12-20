"""Private workspace sign-in. Invitations and password login can coexist."""

import os
import secrets
from urllib.parse import parse_qs

from argon2 import PasswordHasher, Type, extract_parameters
from argon2.exceptions import InvalidHashError, VerificationError

OWNER = "MAPPER_ACCESS_CODE"
HASHER = PasswordHasher(time_cost=2, memory_cost=19456, parallelism=1, type=Type.ID)


class Access:
    def __init__(self) -> None:
        self.codes = {
            key: value.strip().encode()
            for key, value in os.environ.items()
            if (key == OWNER or key.startswith("MAPPER_GUEST_"))
            and 24 <= len(value.strip()) <= 128
            and value.isascii()
        }
        if OWNER not in self.codes:
            raise RuntimeError("Set a random MAPPER_ACCESS_CODE of at least 24 characters.")
        self.username = os.environ.get("MAPPER_USERNAME", "").strip().encode()
        self.password_hash = os.environ.get("MAPPER_PASSWORD_HASH", "").strip()
        if bool(self.username) != bool(self.password_hash):
            raise RuntimeError("Configure both workspace login settings together.")
        if self.password_hash:
            try:
                params = extract_parameters(self.password_hash)
            except (InvalidHashError, ValueError, TypeError):
                raise RuntimeError("Invalid password hash configuration.") from None
            if params.type != Type.ID:
                raise RuntimeError("Set an Argon2id password hash.")

    @property
    def has_password(self) -> bool:
        return bool(self.password_hash)

    def verify(self, body: bytes) -> str | None:
        """Return the member's quota key. Never persist the submitted values."""
        try:
            form = parse_qs(
                body.decode(),
                max_num_fields=2,
                keep_blank_values=True,
                strict_parsing=True,
                errors="strict",
            )
        except ValueError:
            return None
        if set(form) == {"code"} and len(form["code"]) == 1:
            code = form["code"][0].strip().encode()
            return next(
                (name for name, value in self.codes.items() if secrets.compare_digest(code, value)),
                None,
            )
        if not self.has_password or set(form) != {"username", "password"}:
            return None
        password = form["password"][0]
        if not password or len(password) > 256:
            return None
        matches = secrets.compare_digest(form["username"][0].strip().encode(), self.username)
        try:
            # Also check the hash for unknown usernames. Both paths give the same response.
            valid = HASHER.verify(self.password_hash, password)
        except (InvalidHashError, VerificationError):
            return None
        return OWNER if matches and valid else None


if __name__ == "__main__":
    from getpass import getpass

    password = getpass("New workspace password (hidden) ")
    if not password or len(password) > 256 or password != getpass("Repeat password (hidden) "):
        raise SystemExit("Check your entries and try again.")
    print(HASHER.hash(password))
