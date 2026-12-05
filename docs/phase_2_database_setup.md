# Phase 2 - Database Foundation

## Files

- `database/create_database.sql`
- `database/create_tables.sql`
- `database/insert_sample_data.sql`
- `database/constraints.sql`

## Run order

1. Start MySQL 8.0 and open MySQL Workbench or the MySQL command-line client.
2. Run `database/create_database.sql`.
3. Run `database/create_tables.sql`.
4. Run `database/insert_sample_data.sql`.
5. Optionally run `database/constraints.sql`.

The scripts assume the InnoDB storage engine and can be executed repeatedly because the schema script drops and recreates only RentMate tables.

## Quick verification

```sql
USE rentmate;

SHOW TABLES;

SELECT u.full_name, r.role_name
FROM users u
JOIN user_role_assignments ura ON ura.user_id = u.user_id
JOIN user_roles r ON r.role_id = ura.role_id
ORDER BY u.user_id;

SELECT c.category_name,
       COUNT(e.equipment_id) AS equipment_count
FROM categories c
LEFT JOIN equipment e ON e.category_id = c.category_id
GROUP BY c.category_id, c.category_name
ORDER BY c.category_name;
```

## Relational constraints demonstrated

- Primary keys identify every entity.
- Foreign keys preserve referential integrity.
- Unique constraints prevent duplicate emails, category names, role names, and payment references.
- `NOT NULL` prevents missing required values.
- `CHECK` constraints enforce rental rates, deposits, dates, payment amounts, and review ratings.
- `ON DELETE CASCADE` applies only to equipment images, whose life is owned by their equipment.
