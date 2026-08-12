"""Interactively create the first administrator without storing a password in source."""
from getpass import getpass
from config.database import DatabaseConnection
from repositories.user_repository import UserRepository
from repositories.transaction_repository import TransactionRepository
from security.password_manager import PasswordManager
from utils.exceptions import BankingError, ValidationError
from utils.validators import required, validate_email, validate_password, validate_phone

def main():
    try:
        name=required(input("Admin full name: "),"Full name"); email=validate_email(input("Admin email: ")); phone=validate_phone(input("Admin phone: "))
        password=getpass("Admin password: "); confirm=getpass("Confirm password: "); validate_password(password)
        if password != confirm: raise ValidationError("Passwords do not match.")
        db=DatabaseConnection(); users=UserRepository(db); tx=TransactionRepository(db)
        with db.cursor() as (conn,cur):
            if users.find_by_email(email,cur): raise ValidationError("An account with this email already exists.")
            cur.execute("SELECT id FROM users WHERE phone=%s",(phone,))
            if cur.fetchone(): raise ValidationError("An account with this phone already exists.")
            user_id=users.create_user(name,email,phone,PasswordManager.hash_password(password),"ADMIN",cur); tx.audit(user_id,"ADMIN_CREATED","Administrator account created",cur); conn.commit()
        print("Administrator account created.")
    except BankingError as exc: print(f"Unable to create administrator: {exc}")

if __name__ == "__main__": main()
