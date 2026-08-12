from decimal import Decimal, InvalidOperation
from utils.account_generator import AccountGenerator
from utils.exceptions import AccountBlockedError, AuthenticationError, InsufficientFundsError, ValidationError
from utils.validators import validate_amount

class AccountService:
    def __init__(self, db, accounts, transactions, session): self._db,self._accounts,self._tx,self._session=db,accounts,transactions,session
    def account_for_current_user(self):
        user=self._session.current_user()
        if not user: raise AuthenticationError("Please sign in again.")
        account=self._accounts.find_by_user_id(user.user_id)
        if not account: raise AuthenticationError("No account is associated with this user.")
        return account
    def accounts_for_current_user(self):
        user=self._session.current_user()
        if not user: raise AuthenticationError("Please sign in again.")
        return self._accounts.find_all_by_user_id(user.user_id)
    def create_account(self, account_type, raw_initial_deposit):
        user=self._session.current_user()
        if not user: raise AuthenticationError("Please sign in again.")
        account_type=account_type.strip().upper()
        if account_type not in ("SAVINGS", "CURRENT"): raise ValidationError("Select Savings or Current account.")
        try: initial=Decimal(str(raw_initial_deposit or "0"))
        except (InvalidOperation, ValueError) as exc: raise ValidationError("Initial deposit must be numeric.") from exc
        if not initial.is_finite() or initial < 0: raise ValidationError("Initial deposit cannot be negative.")
        initial=initial.quantize(Decimal("0.01"))
        with self._db.cursor() as (conn,cur):
            for _ in range(10):
                number=AccountGenerator.generate()
                if not self._accounts.find_by_account_number(number,cur):
                    account_id=self._accounts.create_account(user.user_id,number,account_type,initial,cur); break
            else: raise ValidationError("Could not generate an account number. Please retry.")
            if initial > 0: self._tx.create_transaction("DEPOSIT",initial,None,account_id,"Initial deposit",cur)
            self._tx.audit(user.user_id,"ACCOUNT_CREATED",f"Created {account_type} account {number}",cur); conn.commit()
        return {"account_number": number, "account_type": account_type, "balance": initial}
    def _active(self, account):
        if account["status"] != "ACTIVE": raise AccountBlockedError("This account is not active.")
    def deposit(self, raw_amount, description="Cash deposit"):
        amount=validate_amount(raw_amount); user=self._session.current_user()
        account=self.account_for_current_user()
        with self._db.cursor() as (conn,cur):
            account=self._accounts.find_by_user_id(user.user_id,cur,True); self._active(account)
            self._accounts.update_balance(account["id"],Decimal(str(account["balance"]))+amount,cur)
            self._tx.create_transaction("DEPOSIT",amount,None,account["id"],description.strip()[:255] or "Cash deposit",cur); self._tx.audit(user.user_id,"DEPOSIT",f"Deposit to {account['account_number']}",cur); conn.commit()
    def withdraw(self, raw_amount, description="Cash withdrawal"):
        amount=validate_amount(raw_amount); user=self._session.current_user()
        with self._db.cursor() as (conn,cur):
            account=self._accounts.find_by_user_id(user.user_id,cur,True); self._active(account); balance=Decimal(str(account["balance"]))
            if balance < amount: raise InsufficientFundsError("Insufficient available balance.")
            self._accounts.update_balance(account["id"],balance-amount,cur)
            self._tx.create_transaction("WITHDRAWAL",amount,account["id"],None,description.strip()[:255] or "Cash withdrawal",cur); self._tx.audit(user.user_id,"WITHDRAWAL",f"Withdrawal from {account['account_number']}",cur); conn.commit()
