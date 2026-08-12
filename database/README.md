# Required Schema Contract

Use the separately supplied MySQL schema for the `secure_banking` database. This application does not create or alter tables.

The schema must expose these columns used by the application:

| Table | Required columns |
|---|---|
| `users` | `id`, `full_name`, `email`, `phone`, `password_hash`, `role`, `failed_login_attempts`, `locked_until`, `last_login` |
| `accounts` | `id`, `user_id`, `account_number`, `account_type`, `balance`, `status` |
| `transactions` | `id`, `transaction_type`, `amount`, `sender_account_id`, `recipient_account_id`, `description`, `status`, `created_at` |
| `login_attempts` | `id`, `email`, `successful`, `attempted_at` |
| `audit_logs` | `id`, `user_id`, `action`, `details`, `created_at` |

`accounts.account_number`, `users.email`, and `users.phone` must be unique. Foreign keys should use InnoDB. Monetary fields should be `DECIMAL(15,2)`, not floating point. Roles are `CUSTOMER` and `ADMIN`; account statuses are `ACTIVE` and `BLOCKED`.
