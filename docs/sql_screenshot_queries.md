# SQL Queries for Workbench Screenshots

Select the `rentmate` schema first. Run the statements for each screenshot separately when you need distinct result grids. Do not include passwords in screenshots.

## 1. Database and row counts
![Database row counts for RentMate](<sql_01_database_counts.png>)

This count was captured before bookings 9 and 10 were added. The current database has 10 bookings; recapture this query if you need a screenshot matching the current database.
```sql
USE rentmate;

SELECT
    DATABASE() AS selected_database,
    (SELECT COUNT(*) FROM users) AS users,
    (SELECT COUNT(*) FROM equipment) AS equipment_items,
    (SELECT COUNT(*) FROM bookings) AS bookings;
```

## 2. Completed booking with renter, owner, and equipment
![Completed booking with renter, owner, and equipment](<sql_02_booking_lifecycle.png>)
```sql
SELECT
    b.booking_id,
    e.equipment_id,
    e.title AS equipment,
    renter.email AS renter,
    owner.email AS owner,
    b.start_date,
    b.end_date,
    b.status,
    b.total_amount
FROM bookings b
JOIN equipment e ON e.equipment_id = b.equipment_id
JOIN users renter ON renter.user_id = b.renter_id
JOIN users owner ON owner.user_id = b.owner_id
WHERE renter.email = 'add@gmail.com'
ORDER BY b.booking_id DESC
LIMIT 10;
```

## 3. Completed simulated payment
![Completed simulated payment](<sql_03_simulated_payment.png>)
```sql
SELECT
    p.payment_id,
    p.booking_id,
    e.title AS equipment,
    p.amount,
    p.payment_method,
    p.payment_status,
    p.paid_at
FROM payments p
JOIN bookings b ON b.booking_id = p.booking_id
JOIN equipment e ON e.equipment_id = b.equipment_id
JOIN users renter ON renter.user_id = b.renter_id
WHERE renter.email = 'add@gmail.com'
ORDER BY p.payment_id DESC
LIMIT 10;
```

## 4. Return record
![Return details and charges](<sql_04_return_record.png>)
```sql
SELECT
    r.return_id,
    r.booking_id,
    e.title AS equipment,
    r.returned_at,
    r.condition_status,
    r.damage_charges,
    r.late_charges,
    r.notes
FROM returns r
JOIN bookings b ON b.booking_id = r.booking_id
JOIN equipment e ON e.equipment_id = b.equipment_id
JOIN users renter ON renter.user_id = b.renter_id
WHERE renter.email = 'add@gmail.com'
ORDER BY r.return_id DESC
LIMIT 10;
```

## 5. Rental history
![Completed rental history row](<sql_05_rental_history.png>)
```sql
SELECT
    h.rental_history_id,
    h.booking_id,
    e.title AS equipment,
    h.rental_start,
    h.rental_end,
    h.final_amount,
    h.completed_at
FROM rental_history h
JOIN equipment e ON e.equipment_id = h.equipment_id
JOIN users renter ON renter.user_id = h.renter_id
WHERE renter.email = 'add@gmail.com'
ORDER BY h.rental_history_id DESC
LIMIT 10;
```
## 6. Review
![Submitted five-star review](<sql_06_review_record.png>)
```sql
SELECT
    r.review_id,
    r.booking_id,
    e.title AS equipment,
    renter.email AS renter,
    r.rating,
    r.comment,
    r.created_at
FROM reviews r
JOIN equipment e ON e.equipment_id = r.equipment_id
JOIN users renter ON renter.user_id = r.renter_id
WHERE renter.email = 'add@gmail.com'
ORDER BY r.review_id DESC
LIMIT 10;
```
## 7. Smoke-test counts and views
![Smoke-test counts and view results](<sql_07_smoke_test_views.png>)
```sql
USE rentmate;

SELECT
    (SELECT COUNT(*) FROM users) AS users,
    (SELECT COUNT(*) FROM equipment) AS equipment_items,
    (SELECT COUNT(*) FROM bookings) AS bookings;

SELECT * FROM available_equipment_view ORDER BY equipment_id;
SELECT * FROM active_bookings_view ORDER BY start_date;
SELECT * FROM owner_rental_summary_view ORDER BY owner_id;
SELECT * FROM payment_history_view ORDER BY payment_id;
SELECT * FROM equipment_rental_report_view ORDER BY equipment_id;
```

Run the statements one at a time if Workbench displays only the last result grid.

## 8. Function results
![Rental-cost and late-charge function results](<sql_08_function_results.png>)
```sql
SELECT
    fn_calculate_rental_cost(
        500.00, '2026-12-05', '2026-12-07', 3000.00
    ) AS expected_rental_total,
    fn_late_return_charge(
        500.00, '2026-12-07', '2026-12-09 10:00:00'
    ) AS expected_late_charge;
```

Expected values: `4000.00` and `1000.00`.

## 9. Cursor output
![Owner earnings cursor output](<sql_09_cursor_output.png>)
```sql
USE rentmate;
CALL sp_owner_earnings_cursor();
```

## 10. Sequential duplicate-booking prevention

Use a future date range with no existing booking or maintenance for equipment `9`. First run this in Connection A and note the dates it prints. If either conflict count is not zero, choose another future range.

The captured 45-day interval is now occupied by booking 9, so choose a different interval when rerunning these statements.

### Supporting screenshots from the earlier equipment 5 conflict test

These captures show the listing and renter selection, followed by an earlier sequential test using renter 7, equipment 5, and January 4–6, 2027. This is separate from the equipment 9 test below.

![Available equipment results used to choose a listing](<sql_setup_available_equipment.png>)
![Active renter IDs used for the earlier test](<sql_setup_renter_ids.png>)
![No existing overlapping booking for equipment 5](<sql_10_no_overlap_equipment5.png>)
![First equipment 5 booking created with ID 7](<sql_10_booking_created_equipment5.png>)
![Duplicate equipment 5 booking rejected; one row remains](<sql_10_duplicate_rejected_equipment5.png>)

```sql
USE rentmate;
SELECT user_id INTO @renter_id FROM users WHERE email = 'add@gmail.com';
SET @equipment_id = 9;
SET @start_date = DATE_ADD(CURDATE(), INTERVAL 45 DAY);
SET @end_date = DATE_ADD(@start_date, INTERVAL 2 DAY);

SELECT @start_date AS start_date, @end_date AS end_date;

SELECT COUNT(*) AS overlapping_bookings
FROM bookings
WHERE equipment_id = @equipment_id
  AND status IN ('pending', 'approved', 'paid', 'active')
  AND start_date < @end_date
  AND end_date > @start_date;

SELECT COUNT(*) AS overlapping_maintenance
FROM equipment_maintenance
WHERE equipment_id = @equipment_id
  AND start_date < @end_date
  AND COALESCE(end_date, '9999-12-31') > @start_date;
```
![Equipment 9 date range has no booking or maintenance conflict](<sql_10_conflict_checks_equipment9.png>)

If both counts are zero, run the following in Connection A:

```sql
SET @booking_id = NULL;
CALL sp_book_equipment(
    @renter_id, @equipment_id, @start_date, @end_date, @booking_id
);
SELECT @booking_id AS created_booking_id;
```
![Equipment 9 booking created with ID 9](<sql_10_booking_created_equipment9.png>)

The next two files are identical copies of this screenshot, not additional executions.

![Duplicate copy of the equipment 9 booking success screenshot](<sql_10_booking_created_equipment9_duplicate_1.png>)
![Second duplicate copy of the equipment 9 booking success screenshot](<sql_10_booking_created_equipment9_duplicate_2.png>)

In Connection B, use the same dates printed by Connection A. Replace the two date values below with those dates:

```sql
USE rentmate;
SELECT user_id INTO @renter_id FROM users WHERE email = 'add@gmail.com';
SET @booking_id = NULL;
CALL sp_book_equipment(
    @renter_id, 9, '2027-01-19', '2027-01-21', @booking_id
);
```

The second call should be rejected with an overlapping-booking error. Then verify exactly one row exists for the dates used:

```sql
SELECT booking_id, equipment_id, renter_id, start_date, end_date, status
FROM bookings
WHERE equipment_id = 9
  AND start_date = '2027-01-19'
  AND end_date = '2027-01-21';
```

Replace the example dates in this verification query too. Run the failed `CALL` and the verification query separately.

## 11. Two-session concurrency test

Use a fresh future interval that is clear of bookings and maintenance. Prepare the same renter, equipment, and dates in two separate Workbench connections. Print the dates in Connection A and copy those exact values into Connection B. Do not use the interval from section 10.

The captured 60-day interval is now occupied by booking 10. For a new concurrency attempt, use a fresh interval; the query below starts 90 days from today.

```sql
USE rentmate;
SELECT user_id INTO @renter_id FROM users WHERE email = 'add@gmail.com';
SET @equipment_id = 9;
SET @start_date = DATE_ADD(CURDATE(), INTERVAL 90 DAY);
SET @end_date = DATE_ADD(@start_date, INTERVAL 2 DAY);
SELECT @start_date AS start_date, @end_date AS end_date;
```
![Shared equipment and date-range setup](<sql_11_shared_interval_setup.png>)

Confirm the interval is clear in Connection A using the overlap checks in section 10. Ensure both connections use exactly the same displayed dates. Then prepare and execute this call in both connections as close together as possible:

```sql
SET @booking_id = NULL;
CALL sp_book_equipment(
    @renter_id, @equipment_id, @start_date, @end_date, @booking_id
);
SELECT @booking_id AS created_booking_id;
```

![Booking call completed successfully](<sql_11_booking_call_success.png>)
![Duplicate booking call rejected with Error 1644](<sql_11_booking_call_rejected_1644.png>)

Finally, in either connection, verify that only one booking exists for the chosen dates:

```sql
SELECT booking_id, equipment_id, renter_id, start_date, end_date, status
FROM bookings
WHERE equipment_id = 9
  AND start_date = '2027-03-05'
  AND end_date = '2027-03-07';
```

Replace the example dates with the dates used in both connections.

The database currently has one matching row (booking 11). The rejection screenshot's SQL editor includes the verification query, but the error stopped execution before that query ran; run the `SELECT` separately and capture its one-row result. The success and rejection screenshots are 47 seconds apart and do not show calls running simultaneously, so they demonstrate sequential duplicate prevention, not simultaneous concurrency.