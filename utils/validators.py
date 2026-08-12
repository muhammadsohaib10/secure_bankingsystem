"""Input validation shared by UI and service layers."""
from __future__ import annotations
import re
from decimal import Decimal, InvalidOperation
from utils.exceptions import ValidationError

EMAIL = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
PHONE = re.compile(r"^\+?[0-9]{10,15}$")

def required(value: str, label: str) -> str:
    value = value.strip()
    if not value: raise ValidationError(f"{label} is required.")
    return value

def validate_email(value: str) -> str:
    value = required(value, "Email").lower()
    if not EMAIL.fullmatch(value): raise ValidationError("Enter a valid email address.")
    return value

def validate_phone(value: str) -> str:
    value = required(value, "Phone")
    if not PHONE.fullmatch(value): raise ValidationError("Enter a valid phone number.")
    return value

def validate_password(value: str) -> None:
    if len(value) < 8 or not re.search(r"[A-Z]", value) or not re.search(r"[a-z]", value) or not re.search(r"\d", value):
        raise ValidationError("Password needs 8+ characters, uppercase, lowercase, and a number.")

def validate_amount(value: str | Decimal) -> Decimal:
    try: amount = Decimal(str(value))
    except (InvalidOperation, ValueError): raise ValidationError("Amount must be numeric.")
    if not amount.is_finite() or amount <= 0: raise ValidationError("Amount must be greater than zero.")
    return amount.quantize(Decimal("0.01"))
