from decimal import Decimal
from utils.exceptions import AccountBlockedError, AuthenticationError, AuthorizationError, InsufficientFundsError, ValidationError
from utils.validators import validate_amount

class TransactionService:
    def __init__(self, db, accounts, transactions, session, users=None): self._db,self._accounts,self._tx,self._session,self._users=db,accounts,transactions,session,users
    def _user(self):
        user=self._session.current_user()
        if not user: raise AuthenticationError("Please sign in again.")
        return user
    def transfer(self, recipient_number, raw_amount, description):
        user=self._user(); amount=validate_amount(raw_amount); recipient_number=recipient_number.strip()
        if not recipient_number: raise ValidationError("Recipient account number is required.")
        with self._db.cursor() as (conn,cur):
            # Lock in stable account-number order to reduce deadlock risk.
            sender=self._accounts.find_by_user_id(user.user_id,cur,True)
            recipient=self._accounts.find_by_account_number(recipient_number,cur,True)
            if not sender or not recipient: raise ValidationError("Recipient account is unavailable.")
            if sender["id"] == recipient["id"]: raise ValidationError("You cannot transfer to your own account.")
            if sender["status"] != "ACTIVE" or recipient["status"] != "ACTIVE": raise AccountBlockedError("One of the accounts is not active.")
            balance=Decimal(str(sender["balance"]))
            if balance < amount: raise InsufficientFundsError("Insufficient available balance.")
            self._accounts.update_balance(sender["id"],balance-amount,cur); self._accounts.update_balance(recipient["id"],Decimal(str(recipient["balance"]))+amount,cur)
            self._tx.create_transaction("TRANSFER",amount,sender["id"],recipient["id"],description.strip()[:255],cur); self._tx.audit(user.user_id,"TRANSFER",f"Transfer to {recipient_number}",cur); conn.commit()
    def get_history(self, transaction_type="", date=""):
        user=self._user()
        with self._db.cursor() as (conn,cur):
            account=self._accounts.find_by_user_id(user.user_id,cur)
            return self._tx.get_account_transactions(account["id"],transaction_type,date,cur)
    def require_admin(self):
        user=self._user()
        if user.role != "ADMIN": raise AuthorizationError("Administrator access is required.")
        return user
    def admin_set_account_status(self, account_id, status):
        admin=self.require_admin()
        if status not in ("ACTIVE","BLOCKED"): raise ValidationError("Invalid account status.")
        with self._db.cursor() as (conn,cur): self._accounts.set_status(account_id,status,cur); self._tx.audit(admin.user_id,"ACCOUNT_"+status,f"Account {account_id} set to {status}",cur); conn.commit()
    def admin_data(self, section):
        self.require_admin()
        with self._db.cursor() as (conn,cur):
            if section=="accounts": return self._accounts.list_accounts(cur)
            if section=="audit": return self._tx.audit_logs(cur)
            if section=="transactions": return self._tx.all_transactions(cur)
            return self._tx.failed_attempts(cur)
    def search_customers(self, term):
        self.require_admin()
        if self._users is None: raise AuthorizationError("Customer search is unavailable.")
        with self._db.cursor() as (conn, cur): return self._users.list_customers(term.strip(), cur)
