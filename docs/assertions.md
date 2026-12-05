# SQL Assertions

An SQL assertion is a schema-level predicate intended to remain true across rows and possibly multiple tables. Unlike a column CHECK, it can describe a database-wide condition.

Standard-SQL theoretical example:

```sql
CREATE ASSERTION no_overlapping_confirmed_bookings
CHECK (
  NOT EXISTS (
    SELECT 1
    FROM bookings a JOIN bookings b
      ON a.equipment_id = b.equipment_id
     AND a.booking_id < b.booking_id
     AND a.status IN ('pending', 'approved', 'paid', 'active')
     AND b.status IN ('pending', 'approved', 'paid', 'active')
     AND a.start_date < b.end_date
     AND b.start_date < a.end_date
  )
);
```

**MySQL 8.0 does not implement `CREATE ASSERTION`; this syntax is illustrative and must not be executed.**

RentMate alternatives:

- Row-level facts: CHECK constraints require positive rates, valid date ordering, non-negative amounts, and ratings from one through five.
- Cross-table validation: booking triggers verify owner/listing consistency, overlaps, payments, and audit changes.
- Concurrent availability: `sp_book_equipment` begins a transaction, locks the equipment row `FOR UPDATE`, checks overlapping requests and maintenance, then inserts or rolls back. The application calls this procedure.

CHECK constraints cannot query another table or safely enforce a cross-row overlap rule. Triggers alone without locking are also insufficient to protect simultaneous requests. See `database/assertions_documentation.sql`, `database/triggers.sql`, and `database/procedures.sql`.
