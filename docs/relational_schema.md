# Relational Schema and Data Dictionary

Notation: **PK** primary key, **FK** foreign key, **UQ** unique, **NN** not null.

| Relation | Main attributes and constraints |
|---|---|
| `USERS` | `user_id BIGINT UNSIGNED PK`; `full_name VARCHAR(100) NN`; `email VARCHAR(255) UQ NN`; `password_hash VARCHAR(255) NN`; `phone VARCHAR(20)`; `status ENUM(active,suspended) NN`; `created_at DATETIME NN` |
| `USER_ROLES` | `role_id BIGINT UNSIGNED PK`; `role_name VARCHAR(20) UQ NN`, limited to renter/owner/admin |
| `USER_ROLE_ASSIGNMENTS` | `user_id FK`, `role_id FK`; composite PK `(user_id, role_id)` |
| `CATEGORIES` | `category_id BIGINT UNSIGNED PK`; `category_name VARCHAR(100) UQ NN`; `description TEXT` |
| `EQUIPMENT` | `equipment_id PK`; `owner_id FK USERS`; `category_id FK CATEGORIES`; title, brand, model, description; `daily_rate DECIMAL(10,2) > 0`; `security_deposit DECIMAL(10,2) >= 0`; condition, availability, location, creation time |
| `EQUIPMENT_IMAGES` | `image_id PK`; `equipment_id FK EQUIPMENT ON DELETE CASCADE`; `image_path VARCHAR(500) NN`; `is_primary BOOLEAN NN`; upload time |
| `BOOKINGS` | `booking_id PK`; `equipment_id`, `renter_id`, `owner_id` FKs; start/end dates; rate/deposit snapshots; total; status; created time. One booking covers `[start_date, end_date)` |
| `PAYMENTS` | `payment_id PK`; `booking_id FK`; positive amount; method/status; unique nullable transaction reference; optional payment time |
| `RENTAL_HISTORY` | `rental_history_id PK`; unique `booking_id FK`; renter/owner/equipment FKs; actual rental dates; final amount; completion time |
| `RETURNS` | `return_id PK`; unique `booking_id FK`; return time and condition; non-negative damage/late charges; notes |
| `REVIEWS` | `review_id PK`; unique `booking_id FK`; renter/equipment FKs; rating CHECK 1–5; comment/time |
| `COMPLAINTS` | `complaint_id PK`; optional booking FK; reporter FK; subject/description; status/resolution/time |
| `NOTIFICATIONS` | `notification_id PK`; user FK; title/message; read flag/time |
| `EQUIPMENT_MAINTENANCE` | `maintenance_id PK`; equipment FK; maintenance type/date interval; non-negative cost; notes |
| `AUDIT_LOGS` | `audit_id PK`; table and record identifier; action; old/new JSON; optional actor FK; timestamp |

## Candidate keys and integrity

- `USERS`: candidate keys are `{user_id}` and `{email}`.
- `USER_ROLES`: `{role_id}` and `{role_name}`.
- `CATEGORIES`: `{category_id}` and `{category_name}`.
- `USER_ROLE_ASSIGNMENTS`: `{user_id, role_id}`.
- `RETURNS`, `REVIEWS`, and `RENTAL_HISTORY`: their generated ID and `booking_id` are candidate keys.
- All tables have entity integrity through non-null primary keys. Foreign keys preserve referential integrity; unique and check constraints enforce additional relational constraints.
- Decimal amounts are stored at fixed precision. Booking rate/deposit snapshots preserve the agreed quote if an owner later changes a listing price.
- Current table definitions are in `database/create_tables.sql`; the migration adds `paid` without deleting existing rows.
