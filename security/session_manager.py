from __future__ import annotations
from dataclasses import dataclass

@dataclass(frozen=True)
class SessionUser:
    user_id: int
    full_name: str
    role: str

class SessionManager:
    """In-memory session holding no credentials or password material."""
    def __init__(self) -> None: self._user: SessionUser | None = None
    def login(self, user_id: int, full_name: str, role: str) -> None: self._user = SessionUser(user_id, full_name, role)
    def logout(self) -> None: self._user = None
    def is_authenticated(self) -> bool: return self._user is not None
    def current_user(self) -> SessionUser | None: return self._user
