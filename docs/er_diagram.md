# RentMate Complete Entity-Relationship Design

## Complete ER diagram

```mermaid
erDiagram
    USERS ||--o{ USER_ROLE_ASSIGNMENTS : "has role assignment"
    USER_ROLES ||--o{ USER_ROLE_ASSIGNMENTS : "is assigned to"
    USERS ||--o{ EQUIPMENT : "owns"
    CATEGORIES ||--o{ EQUIPMENT : "categorizes"
    EQUIPMENT ||--o{ EQUIPMENT_IMAGES : "has"
    USERS ||--o{ BOOKINGS : "rents as renter"
    USERS ||--o{ BOOKINGS : "rents as owner"
    EQUIPMENT ||--o{ BOOKINGS : "is reserved by"
    BOOKINGS ||--o{ PAYMENTS : "has"
    BOOKINGS ||--o| RETURNS : "may generate"
    BOOKINGS ||--o| RENTAL_HISTORY : "may generate"
    USERS o|--o{ REVIEWS : "writes"
    EQUIPMENT o|--o{ REVIEWS : "receives"
    BOOKINGS ||--o| REVIEWS : "may generate"
    BOOKINGS o|--o{ COMPLAINTS : "may have"
    USERS ||--o{ COMPLAINTS : "reports"
    USERS ||--o{ NOTIFICATIONS : "receives"
    EQUIPMENT ||--o{ EQUIPMENT_MAINTENANCE : "has"
    USERS o|--o{ AUDIT_LOGS : "performs"

    USERS {
        bigint user_id PK
        varchar full_name
        varchar email UK
        varchar password_hash
        varchar phone
        enum status
        datetime created_at
    }

    USER_ROLES {
        bigint role_id PK
        varchar role_name UK
    }

    USER_ROLE_ASSIGNMENTS {
        bigint user_id PK,FK
        bigint role_id PK,FK
    }

    CATEGORIES {
        bigint category_id PK
        varchar category_name UK
        text description
    }

    EQUIPMENT {
        bigint equipment_id PK
        bigint owner_id FK
        bigint category_id FK
        varchar title
        varchar brand
        varchar model
        text description
        decimal daily_rate
        decimal security_deposit
        enum condition_status
        enum availability_status
        varchar location
        datetime created_at
    }

    EQUIPMENT_IMAGES {
        bigint image_id PK
        bigint equipment_id FK
        varchar image_path
        boolean is_primary
        datetime uploaded_at
    }

    BOOKINGS {
        bigint booking_id PK
        bigint equipment_id FK
        bigint renter_id FK
        bigint owner_id FK
        date start_date
        date end_date
        decimal daily_rate_snapshot
        decimal security_deposit_snapshot
        decimal total_amount
        enum status
        datetime created_at
    }

    PAYMENTS {
        bigint payment_id PK
        bigint booking_id FK
        decimal amount
        enum payment_method
        enum payment_status
        varchar transaction_reference UK
        datetime paid_at
    }

    RENTAL_HISTORY {
        bigint rental_history_id PK
        bigint booking_id FK,UK
        bigint renter_id FK
        bigint owner_id FK
        bigint equipment_id FK
        date rental_start
        date rental_end
        decimal final_amount
        datetime completed_at
    }

    RETURNS {
        bigint return_id PK
        bigint booking_id FK,UK
        datetime returned_at
        enum condition_status
        decimal damage_charges
        decimal late_charges
        text notes
    }

    REVIEWS {
        bigint review_id PK
        bigint booking_id FK,UK
        bigint renter_id FK
        bigint equipment_id FK
        tinyint rating
        text comment
        datetime created_at
    }

    COMPLAINTS {
        bigint complaint_id PK
        bigint booking_id FK
        bigint reporter_id FK
        varchar subject
        text description
        enum status
        text resolution
        datetime created_at
    }

    NOTIFICATIONS {
        bigint notification_id PK
        bigint user_id FK
        varchar title
        text message
        boolean is_read
        datetime created_at
    }

    EQUIPMENT_MAINTENANCE {
        bigint maintenance_id PK
        bigint equipment_id FK
        varchar maintenance_type
        date start_date
        date end_date
        decimal cost
        text notes
    }

    AUDIT_LOGS {
        bigint audit_id PK
        varchar table_name
        bigint record_id
        varchar action
        json old_value
        json new_value
        bigint performed_by FK
        datetime performed_at
    }
```

## Cardinality-ratio and participation summary

| Relationship | Cardinality ratio | Minimum/maximum participation |
|---|---:|---|
| `USERS` -- `USER_ROLE_ASSIGNMENTS` -- `USER_ROLES` | M:N | Every assignment is linked to one user and one role; a user needs at least one role, while a role may have many users |
| `USERS` owns `EQUIPMENT` | 1:N | An owner has zero or many listings; every listing has exactly one owner |
| `CATEGORIES` contains `EQUIPMENT` | 1:N | A category has zero or many listings; every listing has exactly one category |
| `EQUIPMENT` has `EQUIPMENT_IMAGES` | 1:N | Equipment may have zero or many images; every image belongs to exactly one equipment |
| `USERS` rents `EQUIPMENT` through `BOOKINGS` (renter) | M:N | One user may create many bookings; one equipment may appear in many bookings over time |
| `USERS` owns `EQUIPMENT` through `BOOKINGS` (owner) | M:N | An owner may appear in many bookings; every booking names exactly one owner |
| `EQUIPMENT` has `BOOKINGS` | 1:N | Equipment may have zero or many bookings; every booking references exactly one equipment |
| `BOOKINGS` has `PAYMENTS` | 1:N | A booking may have zero or many payment attempts/refunds; each payment belongs to exactly one booking |
| `BOOKINGS` has `RETURNS` | 1:1 | A booking has zero or one return; a return belongs to exactly one booking |
| `BOOKINGS` has `RENTAL_HISTORY` | 1:1 | A completed booking has zero or one history record; history has exactly one booking |
| `USERS` writes `REVIEWS` | 1:N | A user may write zero or many reviews; each review has exactly one renter |
| `EQUIPMENT` receives `REVIEWS` | 1:N | Equipment may have zero or many reviews; each review belongs to exactly one equipment |
| `BOOKINGS` has `REVIEWS` | 1:1 | A booking has zero or one review; a review belongs to exactly one booking |
| `BOOKINGS` has `COMPLAINTS` | 1:N | A booking may have zero or many complaints; a complaint is linked to at most one booking |
| `USERS` reports `COMPLAINTS` | 1:N | A user may submit zero or many complaints; every complaint has exactly one reporter |
| `USERS` receives `NOTIFICATIONS` | 1:N | A user may receive zero or many notifications; every notification belongs to exactly one user |
| `EQUIPMENT` has `EQUIPMENT_MAINTENANCE` | 1:N | Equipment may have zero or many maintenance records; each record belongs to exactly one equipment |
| `USERS` performs `AUDIT_LOGS` | 1:N | A user may perform zero or many audited actions; an audit actor is optional |

## Entity and relationship notes

- `USERS`, `USER_ROLES`, `CATEGORIES`, `EQUIPMENT`, `BOOKINGS`, and `PAYMENTS` are strong entities.
- `EQUIPMENT_IMAGES` is existence-dependent on `EQUIPMENT` and is an example of a weak entity in the application model; `equipment_id` is its identifying foreign key and deleting equipment cascades to its images.
- `USER_ROLE_ASSIGNMENTS` is the M:N intersection entity between users and roles. Its composite primary key is `(user_id, role_id)`.
- `USERS` is the shared supertype for renter, owner, and administrator roles. Role-specific data is not duplicated in separate login tables.
- `renter_id` and `owner_id` are separate role-playing relationships from `USERS` to `BOOKINGS`.
- The unique foreign keys on `RETURNS.booking_id`, `RENTAL_HISTORY.booking_id`, and `REVIEWS.booking_id` enforce optional 1:1 relationships.
- The model uses the same equipment and owner/renter snapshot values in `RENTAL_HISTORY` and `BOOKINGS` to preserve booking facts over time.

## ER-to-relational mapping

1. Strong entities are mapped directly to tables with primary keys.
2. M:N relationships are mapped to an intersection table. `USER_ROLE_ASSIGNMENTS` contains the two foreign keys and uses a composite primary key.
3. 1:N relationships place the foreign key on the many-side table.
4. Optional 1:1 relationships place a unique foreign key on the dependent table.
5. `EQUIPMENT_IMAGES` is represented by a table whose identifying relationship is enforced by a non-null equipment foreign key.
6. Role-playing relationships are represented by separate `renter_id` and `owner_id` foreign keys, both referencing `USERS`.
7. `COMPLAINTS.booking_id` is nullable because a complaint may concern the service or an account rather than a specific booking.
8. `AUDIT_LOGS.performed_by` is nullable because an action may be automatic or the actor may no longer be identifiable.
