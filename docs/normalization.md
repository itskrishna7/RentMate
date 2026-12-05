# RentMate Normalization Demonstration

## Starting unnormalized relation

Assume a single export row per booking:

`RENTAL_EXPORT(booking_id, renter_id, renter_email, equipment_id, title, owner_id, owner_name, category_id, category_name, daily_rate, start_date, end_date, image_paths, payment_refs)`

`image_paths` and `payment_refs` contain comma-separated lists, and repeated equipment/renter values occur for every booking. This violates 1NF because fields are not atomic.

## Functional dependencies and keys

Under the application rules:

- `booking_id -> renter_id, equipment_id, owner_id, start_date, end_date, daily_rate_snapshot, security_deposit_snapshot, total_amount, status`
- `user_id -> full_name, email, password_hash, status`; `email -> user_id, full_name, password_hash, status`
- `equipment_id -> owner_id, category_id, title, brand, model, daily_rate, security_deposit`
- `category_id -> category_name, description`
- `image_id -> equipment_id, image_path, is_primary`
- `payment_id -> booking_id, amount, payment_status, transaction_reference`

For the relation restricted to one row per booking, `{booking_id}` is a candidate key. Its closure contains every booking attribute. In a hypothetical line-item relation `{booking_id, equipment_id, quantity, title, agreed_daily_rate}`, the key is `{booking_id, equipment_id}`. `title` depends only on `equipment_id`, a partial dependency; it is non-prime because it is not part of any candidate key. The key attributes are prime.

## 1NF

Replace `image_paths` and `payment_refs` with one value per row or, better, separate child relations. Each field now contains a single scalar value.

## 2NF

For the line-item example:

`RENTAL_LINE(booking_id, equipment_id, quantity, title, agreed_daily_rate)`

The composite key is `(booking_id, equipment_id)`, but `equipment_id -> title` is a partial dependency. Decompose:

- `RENTAL_LINE(booking_id, equipment_id, quantity, agreed_daily_rate)`
- `EQUIPMENT(equipment_id, title, ...)`

The actual schema uses `BOOKINGS` and `EQUIPMENT` separately. Agreed rate snapshots remain with the booking because the quote is determined by the booking.

## 3NF

Consider:

`BOOKING_REPORT(booking_id, equipment_id, category_id, category_name, owner_id, owner_name, start_date)`

Dependencies include `booking_id -> equipment_id, owner_id, start_date`, `equipment_id -> category_id`, `category_id -> category_name`, and `owner_id -> owner_name`. There are transitive dependencies from booking to category name and owner name. Decompose into:

- `BOOKINGS(booking_id, equipment_id, owner_id, start_date, ...)`
- `EQUIPMENT(equipment_id, category_id, ...)`
- `CATEGORIES(category_id, category_name, ...)`
- `USERS(user_id, full_name, ...)`

Each non-key attribute then depends on the key, the whole key, and nothing but the key for these relations.

## BCNF

`EQUIPMENT_CATEGORY(equipment_id, category_id, category_name)` has `equipment_id -> category_id, category_name` and `category_id -> category_name`. The determinant `category_id` is not a superkey, so this relation violates BCNF. Decompose losslessly into:

- `EQUIPMENT(equipment_id, category_id)`
- `CATEGORY(category_id, category_name)`

The common attribute `category_id` is a key in `CATEGORY`, making the decomposition lossless. The dependency `category_id -> category_name` is preserved in the category relation.

## 4NF and multivalued dependencies

Suppose an equipment export combines independent image and maintenance lists:

`EQUIPMENT_MEDIA_MAINTENANCE(equipment_id, image_path, maintenance_id)`

For an equipment item, image choices and maintenance events are independent, yielding `equipment_id ->> image_path` and `equipment_id ->> maintenance_id`. Their cross product creates redundant tuples. Decompose into:

- `EQUIPMENT_IMAGES(equipment_id, image_path, ...)`
- `EQUIPMENT_MAINTENANCE(equipment_id, maintenance_id, ...)`

Both independent multivalued facts are separated in the actual design.

## 5NF and join dependencies

A hypothetical `OWNER_EQUIPMENT_CATEGORY(owner_id, equipment_id, category_id)` can be decomposed into `OWNER_EQUIPMENT`, `OWNER_CATEGORY`, and `EQUIPMENT_CATEGORY` **only if** the domain rule guarantees every valid triple is exactly the join of those three pairwise relations. Without that constraint, decomposition would invent spurious owner/equipment/category combinations. This is a theoretical 5NF example, not a proposed RentMate table. In a genuine join dependency, the decomposition is lossless and avoids storing redundant triples.

## Design properties

- Prefer atomic values, avoid duplicated facts, and use stable keys.
- Keep owner/category descriptive attributes in their own relations.
- Decompositions above are lossless under the stated dependencies; dependency preservation is checked by keeping each determinant/dependent pair together where possible.
- `RENTAL_HISTORY` intentionally stores a completion snapshot for history/reporting; it is an event record, not a duplicate source for live booking status.
