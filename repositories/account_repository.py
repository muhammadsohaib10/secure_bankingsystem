class AccountRepository:
    def __init__(self, db): self._db = db
    def create_account(self, user_id, number, account_type, initial_balance, cursor):
        cursor.execute("INSERT INTO accounts (user_id, account_number, account_type, balance, status) VALUES (%s,%s,%s,%s,'ACTIVE')", (user_id, number, account_type, initial_balance))
        return cursor.lastrowid
    def find_by_user_id(self, user_id, cursor=None, lock=False):
        q = "SELECT * FROM accounts WHERE user_id=%s" + (" FOR UPDATE" if lock else "")
        if cursor: cursor.execute(q, (user_id,)); return cursor.fetchone()
        with self._db.cursor() as (c, cur): cur.execute(q, (user_id,)); return cur.fetchone()
    def find_all_by_user_id(self, user_id, cursor=None):
        query = "SELECT * FROM accounts WHERE user_id=%s ORDER BY id"
        if cursor: cursor.execute(query, (user_id,)); return cursor.fetchall()
        with self._db.cursor() as (c, cur): cur.execute(query, (user_id,)); return cur.fetchall()
    def find_by_account_number(self, number, cursor=None, lock=False):
        q = "SELECT * FROM accounts WHERE account_number=%s" + (" FOR UPDATE" if lock else "")
        if cursor: cursor.execute(q, (number,)); return cursor.fetchone()
        with self._db.cursor() as (c, cur): cur.execute(q, (number,)); return cur.fetchone()
    def update_balance(self, account_id, amount, cursor): cursor.execute("UPDATE accounts SET balance=%s WHERE id=%s", (amount, account_id))
    def set_status(self, account_id, status, cursor): cursor.execute("UPDATE accounts SET status=%s WHERE id=%s", (status, account_id))
    def list_accounts(self, cursor): cursor.execute("SELECT a.*, u.full_name, u.email FROM accounts a JOIN users u ON u.id=a.user_id ORDER BY a.id DESC"); return cursor.fetchall()
