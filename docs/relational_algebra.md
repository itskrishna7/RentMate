# Relational Algebra Examples

Use the relations `USERS`, `EQUIPMENT`, `CATEGORIES`, `BOOKINGS`, and `PAYMENTS`.

| Operation | Notation and purpose | Equivalent SQL / result |
|---|---|---|
| Selection | `σ status='available'(EQUIPMENT)` filters rows | `SELECT * FROM equipment WHERE availability_status='available';` returns available listings |
| Projection | `π title,daily_rate(EQUIPMENT)` selects attributes | `SELECT title, daily_rate FROM equipment;` returns just those columns |
| Rename | `ρ E(EQUIPMENT)` renames a relation | `SELECT e.title FROM equipment AS e;` makes an alias |
| Union | `R ∪ S` combines union-compatible tuples | `SELECT renter_id FROM bookings UNION SELECT owner_id FROM bookings;` returns distinct related user IDs |
| Difference | `R − S` tuples in R not S | `SELECT user_id FROM users EXCEPT SELECT renter_id FROM bookings;` returns users who never rented (MySQL 8.0.31+) |
| Cartesian product | `CATEGORIES × rates` pairs every row | `SELECT c.category_name, x.rate FROM categories c CROSS JOIN (SELECT 250 rate UNION ALL SELECT 500) x;` returns every planned combination |
| Theta/equi join | `EQUIPMENT ⋈ equipment.category_id=categories.category_id CATEGORIES` combines related rows | `SELECT e.title,c.category_name FROM equipment e JOIN categories c ON c.category_id=e.category_id;` |
| Natural join | Join on same-named attributes | `SELECT title,category_name FROM equipment NATURAL JOIN categories;` joins on `category_id`; explicit `ON` is usually safer |
| Left outer join | Keep all left rows, matching right rows when available | `SELECT c.category_name,e.title FROM categories c LEFT JOIN equipment e ON e.category_id=c.category_id;` includes empty categories |
| Right outer join | Keep all right rows | `SELECT c.category_name,e.title FROM equipment e RIGHT JOIN categories c ON c.category_id=e.category_id;` |
| Division | Renter has booked every equipment item in category C | See the double `NOT EXISTS` query in `database/advanced_queries.sql`; it returns renters for whom no category item is missing |
| Group/aggregate | `γ category_id; COUNT(*) (EQUIPMENT)` groups and aggregates | `SELECT category_id,COUNT(*) FROM equipment GROUP BY category_id;` |

Relations for set operations must have the same number of compatible columns. SQL uses bag semantics by default; `UNION` removes duplicates while `UNION ALL` preserves them. MySQL 8.0.46 supports `INTERSECT` and `EXCEPT` (available since 8.0.31).
