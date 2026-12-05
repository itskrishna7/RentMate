# Phase 3 - Views, Queries, and Stored SQL Objects

This phase adds reusable reporting views, relational queries, booking/payment validation triggers, stored routines, and a cursor demonstration.

## Run order in MySQL Workbench

Open each script using **File > Open SQL Script**, then execute it with the lightning-bolt button:

1. `database/phase_3_migration.sql` (adds the `paid` booking state without deleting existing rows)
2. `database/functions.sql`
3. `database/triggers.sql`
4. `database/procedures.sql`
5. `database/cursors.sql`
6. `database/views.sql`
7. `database/advanced_queries.sql` (demonstration SELECTs)

Do not rerun `database/create_tables.sql` to apply this phase; it drops and rebuilds the project tables.

The routines use `DELIMITER` blocks. Execute the full script, not a selection containing just one statement.

## Objects included

- Five reporting views: current-day equipment availability, approved/paid/in-progress bookings, owner earnings, payment history, and equipment performance.
- `owner_equipment_simple_view` demonstrates an updatable single-table view with `WITH CHECK OPTION`; the aggregate/join reporting views are read-only.
- Report and search examples using inner, left, right, cross, natural, and self joins; subqueries; `EXISTS`; `NOT EXISTS`; grouping; aggregates; `UNION`; `INTERSECT`; and `EXCEPT`.
- MySQL 8.0.31+ supports `INTERSECT` and `EXCEPT`; both are available in MySQL 8.0.46.
- Two stored functions for rental price and late-return fees.
- Three stored procedures for transactional booking, owner earnings, and date-range reports.
- Triggers for booking/date/overlap checks, maintenance conflicts, audit logging, payment validation, payment-to-booking status, and active-booking deletion protection.
- A cursor procedure that builds an owner earnings result set through row-by-row processing.

## Important behavior

- Rental date ranges are half-open: start date is included and end date is the return boundary. A booking from Dec 5 to Dec 7 represents two rental days.
- A pending booking reserves its date range until rejected or cancelled. Overlap checks use `start < requested_end AND end > requested_start`.
- The booking procedure locks the equipment row with `FOR UPDATE`, checks conflicts and maintenance, then inserts within a transaction. The application should call this procedure rather than insert bookings directly.
- `sp_book_equipment` starts and commits its own transaction; call it outside an existing application transaction.
- A completed payment must equal the booking total. Deposits are included in the booking total and excluded from the owner earnings report.
- The availability view reports equipment available today. A requested future range must be checked through the booking procedure.
- `paid` means payment completed after owner approval; `active` means the rental is in progress.
- Owner earnings exclude the security deposit and count only completed bookings with at least one completed payment.
- The views containing joins or aggregate results are read-only reporting views.
- Triggers help protect direct SQL writes, but the transaction and equipment-row lock in `sp_book_equipment` are the concurrency control for simultaneous requests.

## Smoke checks

```sql
USE rentmate;
SELECT * FROM available_equipment_view;
SELECT * FROM active_bookings_view;
SELECT * FROM owner_rental_summary_view;
SELECT * FROM payment_history_view;
SELECT * FROM equipment_rental_report_view;

SELECT fn_calculate_rental_cost(500.00, '2026-12-05', '2026-12-07', 3000.00) AS expected_4000;
SELECT fn_late_return_charge(500.00, '2026-12-07', '2026-12-09 10:00:00') AS expected_1000;

CALL sp_owner_earnings_cursor();
```

The first function query returns `4000.00`; the late charge example returns `1000.00`.

To test a booking once, select a future range that does not overlap another pending, approved, paid, or active booking:

```sql
SET @new_booking_id = NULL;
CALL sp_book_equipment(1, 1, '2026-12-10', '2026-12-12', @new_booking_id);
SELECT @new_booking_id AS created_booking_id;
```

That call creates a real pending booking and reserves the equipment for those dates. Run it only once unless you intentionally choose a different non-overlapping range. A second overlapping call should return the procedure's clear overlap error.
