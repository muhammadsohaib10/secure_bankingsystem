from __future__ import annotations
import secrets

class AccountGenerator:
    """Generates non-sequential public account identifiers."""
    @staticmethod
    def generate() -> str:
        return "PK" + str(secrets.randbelow(9000000000) + 1000000000)
