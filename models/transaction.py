from dataclasses import dataclass
from decimal import Decimal
@dataclass(frozen=True)
class Transaction:
    id: int; transaction_type: str; amount: Decimal; description: str; status: str
