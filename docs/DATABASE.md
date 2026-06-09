# Database & Internal API Reference

## Database

The application uses **MySQL**. On first run, `database.init_schema()` creates the
database (if missing) and the three tables below using `CREATE TABLE IF NOT EXISTS`.

### Schema

#### `users`
| Column          | Type            | Notes                       |
| --------------- | --------------- | --------------------------- |
| `username`      | VARCHAR(100) PK | Login name                  |
| `password_hash` | VARCHAR(255)    | PBKDF2-HMAC-SHA256 hash     |
| `created_at`    | TIMESTAMP       | Defaults to now             |

#### `customers`
| Column        | Type           | Notes                                       |
| ------------- | -------------- | ------------------------------------------- |
| `account_no`  | BIGINT PK      | 7-digit generated account number           |
| `owner`       | VARCHAR(100)   | FK → `users.username` (ON DELETE SET NULL)  |
| `bank_name`   | VARCHAR(50)    |                                             |
| `bank_branch` | VARCHAR(50)    |                                             |
| `name`        | VARCHAR(100)   | Customer name (required)                    |
| `address`     | VARCHAR(255)   |                                             |
| `area_code`   | INT            | PIN code                                    |
| `phone_no`    | VARCHAR(20)    | Stored as text to preserve leading `+`/`0`  |
| `email`       | VARCHAR(255)   |                                             |
| `box_id`      | VARCHAR(50)    | Meter box identifier                        |
| `created_at`  | TIMESTAMP      |                                             |

#### `transactions`
| Column         | Type             | Notes                                      |
| -------------- | ---------------- | ------------------------------------------ |
| `id`           | BIGINT PK AI     | Auto-increment                             |
| `account_no`   | BIGINT           | FK → `customers.account_no` (ON DELETE CASCADE) |
| `units`        | INT              | Units consumed                             |
| `billed_on`    | DATE             | Bill date                                  |
| `base_amount`  | DECIMAL(12,2)    | `units * unit_rate`                        |
| `fine`         | DECIMAL(12,2)    | Late fee                                   |
| `gst`          | DECIMAL(12,2)    | Tax                                        |
| `total_amount` | DECIMAL(12,2)    | Grand total                                |
| `paid`         | TINYINT(1)       | `0` = unpaid, `1` = paid                   |
| `created_at`   | TIMESTAMP        |                                            |

### Entity relationships

```
users (1) ──< (N) customers (1) ──< (N) transactions
```

Deleting a customer cascades to its transactions. Deleting a user nulls the
`owner` on its customers (the customer/billing records are retained).

## Internal API (Python)

These are the main functions other modules / contributors will use.

### `ebs.billing`
- `compute_bill(units, *, billed_on, due_date, unit_rate=, fine_per_day=, gst_rate=) -> Bill`
  — pure; computes an itemised `Bill` dataclass.
- `meter_reading(*, low=0, high=100) -> int` — simulated units.
- `has_outstanding_bill(account_no) -> bool`
- `record_transaction(account_no, bill, *, billed_on, paid) -> None`

### `ebs.auth`
- `register_user(username, password) -> None` — raises `ValueError` on bad input/dupes.
- `authenticate(username, password) -> bool`
- `username_exists(username) -> bool`

### `ebs.customers`
- `generate_account_number() -> int`
- `create_customer(customer, *, owner=None) -> None`
- `get_customer(account_no) -> Customer | None`
- `delete_account(account_no, username) -> bool`
- `fetch_billing_series() -> list[tuple[int, float]]`
- `fetch_transactions(account_no) -> list[tuple]`

### `ebs.security`
- `hash_password(password) -> str`
- `verify_password(password, stored) -> bool`

### `ebs.database`
- `get_connection()` — context manager yielding a live connection.
- `init_schema() -> None`
- `DatabaseError` — raised on connection/query failure.
