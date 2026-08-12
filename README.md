# Secure Banking Educational Simulator

This is a desktop learning project, not production-grade banking software. It demonstrates layered Python design, bcrypt password storage, parameterized MySQL queries, role authorization, audit records, and atomic financial updates.

## Requirements

- Python 3.10+ and XAMPP MySQL running
- A supplied schema loaded into a database named `secure_banking`; see [database/README.md](database/README.md) for the required column contract.

## Windows setup

```powershell
cd C:\Users\Hp\Desktop\secure_banking
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Start MySQL in the XAMPP control panel, create/import the supplied `secure_banking` schema in phpMyAdmin, then edit `.env` if your MySQL settings differ. Do not commit `.env`.

Create the first administrator interactively:

```powershell
python -m scripts.create_admin
```

The command uses hidden password input, validates it, hashes it with bcrypt, and never prints it. Then start the application:

```powershell
python app.py
```

Customers register through the application and receive a unique `PK`-prefixed account number. Use the administrator account to review accounts, audit logs, and failed logins, and to block or unblock accounts.

After a customer signs in, the sidebar opens every customer workflow: account details, creation of additional Savings or Current accounts, deposit, withdrawal, transfer, transaction history, password change, and logout. Additional account creation validates the initial deposit and uses one database transaction for the account row, optional deposit transaction, and audit entry.

## Architecture

- `ui/`: Tkinter screens only; no SQL.
- `services/`: business validation, authentication/authorization, and transaction boundaries.
- `repositories/`: parameterized database access only.
- `models/`: domain objects; `Account` keeps account number and balance private.
- `security/`: bcrypt hashing and a password-free in-memory session.
- `config/`: environment-based MySQL connection factory.

## Security behavior

Passwords are bcrypt hashes in `users.password_hash`; plaintext passwords are never saved in the database or session. Login failures are recorded, counters are updated, and lockouts are configurable through `.env`. Every repository query has bound parameters.

Deposit, withdrawal, and transfer run on one MySQL connection with `autocommit=False`. A failure rolls back the balance update, transaction row, and audit row together. Account records are selected with `FOR UPDATE` before balance changes. Services also check the current role; the UI hiding a control is never treated as authorization.

## Tests

```powershell
python -m unittest discover -s tests -v
```

The included unit tests cover password hashing/verification, validation, and sessions without requiring a MySQL server. Database integration tests should run against a disposable schema, never a real financial system.

## Important limitations

This educational example does not implement TLS database connections, MFA, rate limiting at the network edge, immutable external audit storage, encryption at rest, double-entry ledger accounting, regulatory controls, or production monitoring. Do not use it for real money or personal financial data.
