class BankingError(Exception):
    """Base user-safe application error."""

class ValidationError(BankingError): pass
class AuthenticationError(BankingError): pass
class AuthorizationError(BankingError): pass
class InsufficientFundsError(BankingError): pass
class AccountBlockedError(BankingError): pass
class DatabaseError(BankingError): pass
class TransactionError(BankingError): pass
