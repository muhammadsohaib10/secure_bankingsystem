class TransactionRepository:
    def __init__(self, db): self._db = db
    def create_transaction(self, tx_type, amount, sender_id, recipient_id, description, cursor):
        cursor.execute("INSERT INTO transactions (transaction_type, amount, from_account_id, to_account_id, description, transaction_status) VALUES (%s,%s,%s,%s,%s,'SUCCESS')", (tx_type, amount, sender_id, recipient_id, description))
    def audit(self, user_id, action, description, cursor): cursor.execute("INSERT INTO audit_logs (user_id, action, description) VALUES (%s,%s,%s)", (user_id, action, description))
    def login_attempt(self, email, successful, cursor): cursor.execute("INSERT INTO login_attempts (email, success, attempted_at) VALUES (%s,%s,NOW())", (email, successful))
    def get_account_transactions(self, account_id, tx_type, date, cursor):
        q = "SELECT t.*, t.transaction_status AS status, t.from_account_id AS sender_account_id, t.to_account_id AS recipient_account_id, s.account_number sender, r.account_number recipient FROM transactions t LEFT JOIN accounts s ON s.id=t.from_account_id LEFT JOIN accounts r ON r.id=t.to_account_id WHERE (t.from_account_id=%s OR t.to_account_id=%s)"; p=[account_id,account_id]
        if tx_type: q += " AND t.transaction_type=%s"; p.append(tx_type)
        if date: q += " AND DATE(t.created_at)=%s"; p.append(date)
        q += " ORDER BY t.created_at DESC"; cursor.execute(q, tuple(p)); return cursor.fetchall()
    def audit_logs(self, cursor): cursor.execute("SELECT a.*, u.full_name FROM audit_logs a LEFT JOIN users u ON u.id=a.user_id ORDER BY a.created_at DESC"); return cursor.fetchall()
    def failed_attempts(self, cursor): cursor.execute("SELECT * FROM login_attempts WHERE success=0 ORDER BY attempted_at DESC"); return cursor.fetchall()
    def all_transactions(self, cursor):
        cursor.execute("SELECT t.*, t.transaction_status AS status, s.account_number sender, r.account_number recipient FROM transactions t LEFT JOIN accounts s ON s.id=t.from_account_id LEFT JOIN accounts r ON r.id=t.to_account_id ORDER BY t.created_at DESC")
        return cursor.fetchall()
