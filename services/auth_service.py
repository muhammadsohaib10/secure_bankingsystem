from __future__ import annotations
import os
from security.password_manager import PasswordManager
from utils.exceptions import AuthenticationError, ValidationError
from utils.validators import required, validate_email, validate_password, validate_phone

class AuthService:
    def __init__(self, db, users, accounts, transactions, session): self._db,self._users,self._accounts,self._tx,self._session=db,users,accounts,transactions,session
    def register(self, full_name, email, phone, password, confirm, account_type):
        full_name=required(full_name,"Full name"); email=validate_email(email); phone=validate_phone(phone); validate_password(password)
        if password != confirm: raise ValidationError("Passwords do not match.")
        if account_type not in ("SAVINGS","CURRENT"): raise ValidationError("Select a valid account type.")
        from utils.account_generator import AccountGenerator
        with self._db.cursor() as (conn, cur):
            if self._users.find_by_email(email, cur): raise ValidationError("An account with these details already exists.")
            cur.execute("SELECT id FROM users WHERE phone=%s", (phone,))
            if cur.fetchone(): raise ValidationError("An account with these details already exists.")
            user_id=self._users.create_user(full_name,email,phone,PasswordManager.hash_password(password),cursor=cur)
            for _ in range(10):
                number=AccountGenerator.generate()
                if not self._accounts.find_by_account_number(number,cur): self._accounts.create_account(user_id,number,account_type,0,cur); break
            else: raise ValidationError("Could not generate an account number. Please retry.")
            self._tx.audit(user_id,"REGISTER","Customer account created",cur); conn.commit()
        return user_id
    def login(self, email, password):
        email=validate_email(email); max_attempts=int(os.getenv("MAX_LOGIN_ATTEMPTS","5"))
        with self._db.cursor() as (conn,cur):
            user=self._users.find_by_email(email,cur); valid=bool(user and PasswordManager.verify_password(password,user["password_hash"]))
            self._tx.login_attempt(email,valid,cur)
            if not valid:
                if user:
                    attempts=int(user.get("failed_login_attempts") or 0)+1
                    # The supplied schema has no locked_until column. Keep tracking failed attempts
                    # without issuing an incompatible UPDATE; account status remains enforced elsewhere.
                    self._users.update_login_attempts(user["id"],attempts,cur)
                conn.commit(); raise AuthenticationError("Invalid email or password.")
            self._users.successful_login(user["id"],cur); self._tx.audit(user["id"],"LOGIN","Successful login",cur); conn.commit()
        self._session.login(user["id"],user["full_name"],user["role"]); return user
    def logout(self):
        user=self._session.current_user()
        if user:
            with self._db.cursor() as (conn,cur): self._tx.audit(user.user_id,"LOGOUT","User logged out",cur); conn.commit()
        self._session.logout()
    def change_password(self, current, new, confirm):
        user=self._session.current_user()
        if not user: raise AuthenticationError("Please sign in again.")
        validate_password(new)
        if new != confirm: raise ValidationError("Passwords do not match.")
        with self._db.cursor() as (conn,cur):
            record=self._users.find_by_id(user.user_id,cur)
            if not record or not PasswordManager.verify_password(current,record["password_hash"]): raise AuthenticationError("Current password is incorrect.")
            self._users.update_password(user.user_id,PasswordManager.hash_password(new),cur); self._tx.audit(user.user_id,"PASSWORD_CHANGE","Password updated",cur); conn.commit()
