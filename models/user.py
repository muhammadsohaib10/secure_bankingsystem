from dataclasses import dataclass
@dataclass(frozen=True)
class User:
    id: int; full_name: str; email: str; phone: str; role: str = "CUSTOMER"
