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

SELECT fn_calculate_rental_cost(500.00, '2026-12-05', '2026-12-07', 3000.00)
    AS expected_rental_total_4000;
SELECT fn_late_return_charge(500.00, '2026-12-07', '2026-12-09 10:00:00')
    AS expected_late_charge_1000;

CALL sp_owner_earnings_cursor();
