from __future__ import annotations
from datetime import datetime

class UserRepository:
    def __init__(self, db): self._db = db
    def find_by_email(self, email, cursor=None):
        if cursor: cursor.execute("SELECT * FROM users WHERE email = %s", (email,)); return cursor.fetchone()
        with self._db.cursor() as (c, cur): cur.execute("SELECT * FROM users WHERE email = %s", (email,)); return cur.fetchone()
    def find_by_id(self, user_id, cursor=None):
        if cursor: cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,)); return cursor.fetchone()
        with self._db.cursor() as (c, cur): cur.execute("SELECT * FROM users WHERE id = %s", (user_id,)); return cur.fetchone()
    def create_user(self, full_name, email, phone, password_hash, role="CUSTOMER", cursor=None):
        query = "INSERT INTO users (full_name, email, phone, password_hash, role, failed_login_attempts) VALUES (%s, %s, %s, %s, %s, 0)"
        cursor.execute(query, (full_name, email, phone, password_hash, role)); return cursor.lastrowid
    def update_login_attempts(self, user_id, attempts, cursor=None):
        cursor.execute("UPDATE users SET failed_login_attempts=%s WHERE id=%s", (attempts, user_id))
    def successful_login(self, user_id, cursor=None):
        cursor.execute("UPDATE users SET failed_login_attempts=0, last_login=NOW() WHERE id=%s", (user_id,))
    def update_password(self, user_id, password_hash, cursor=None): cursor.execute("UPDATE users SET password_hash=%s WHERE id=%s", (password_hash, user_id))
    def list_customers(self, term, cursor):
        cursor.execute("SELECT id, full_name, email, phone, role FROM users WHERE role='CUSTOMER' AND (full_name LIKE %s OR email LIKE %s) ORDER BY full_name", (f"%{term}%", f"%{term}%")); return cursor.fetchall()
