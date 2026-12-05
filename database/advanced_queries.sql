USE rentmate;

-- Variables used by date-range examples below.
SET @period_start = '2026-01-01';
SET @period_end = '2027-01-01';

-- INNER JOIN: equipment with its category and owner.
SELECT e.title, c.category_name, u.full_name AS owner_name
FROM equipment e
INNER JOIN categories c ON c.category_id = e.category_id
INNER JOIN users u ON u.user_id = e.owner_id;

-- LEFT JOIN: include categories even when they have no equipment.
SELECT c.category_name, e.title
FROM categories c
LEFT JOIN equipment e ON e.category_id = c.category_id
ORDER BY c.category_name, e.title;

-- RIGHT JOIN: include every category, including categories without equipment.
SELECT c.category_name, e.title
FROM equipment e
RIGHT JOIN categories c ON c.category_id = e.category_id
ORDER BY c.category_name, e.title;

-- CROSS JOIN: all possible category/rental-rate combinations for planning.
SELECT c.category_name, rates.daily_rate
FROM categories c
CROSS JOIN (
    SELECT 250.00 AS daily_rate
    UNION ALL SELECT 500.00
    UNION ALL SELECT 1000.00
) AS rates;

-- NATURAL JOIN uses the shared category_id column. Explicit ON joins are safer
-- in evolving schemas because NATURAL JOIN changes when column names change.
SELECT title, category_name
FROM equipment NATURAL JOIN categories;

-- SELF JOIN: compare equipment listings from the same category.
SELECT e1.title AS first_item, e2.title AS second_item, c.category_name
FROM equipment e1
JOIN equipment e2
  ON e1.category_id = e2.category_id
 AND e1.equipment_id < e2.equipment_id
JOIN categories c ON c.category_id = e1.category_id;

-- 1. Users who have never rented anything.
SELECT u.user_id, u.full_name, u.email
FROM users u
JOIN user_role_assignments ura ON ura.user_id = u.user_id
JOIN user_roles r ON r.role_id = ura.role_id AND r.role_name = 'renter'
WHERE NOT EXISTS (
    SELECT 1 FROM bookings b WHERE b.renter_id = u.user_id
);

-- 2. Equipment with no booking history.
SELECT e.equipment_id, e.title
FROM equipment e
WHERE NOT EXISTS (
    SELECT 1 FROM bookings b WHERE b.equipment_id = e.equipment_id
);

-- 3. Most-rented categories (completed rentals).
SELECT c.category_id, c.category_name, COUNT(*) AS completed_rentals
FROM categories c
JOIN equipment e ON e.category_id = c.category_id
JOIN bookings b ON b.equipment_id = e.equipment_id
WHERE b.status = 'completed'
GROUP BY c.category_id, c.category_name
ORDER BY completed_rentals DESC, c.category_name;

-- 4. Owners' rental income, excluding refundable security deposits.
SELECT u.user_id AS owner_id, u.full_name,
       SUM(b.daily_rate_snapshot * DATEDIFF(b.end_date, b.start_date)) AS rental_earnings
FROM users u
JOIN bookings b ON b.owner_id = u.user_id AND b.status = 'completed'
WHERE EXISTS (
    SELECT 1 FROM payments p
    WHERE p.booking_id = b.booking_id AND p.payment_status = 'completed'
)
GROUP BY u.user_id, u.full_name
ORDER BY rental_earnings DESC;

-- 5. Equipment without an overlapping booking in the selected half-open period.
SELECT e.equipment_id, e.title
FROM equipment e
WHERE NOT EXISTS (
    SELECT 1
    FROM bookings b
    WHERE b.equipment_id = e.equipment_id
      AND b.status IN ('pending', 'approved', 'paid', 'active')
      AND b.start_date < @period_end
      AND b.end_date > @period_start
);

-- 6. Renters who booked every item in the selected category (relational division).
SELECT u.user_id, u.full_name
FROM users u
JOIN user_role_assignments ura ON ura.user_id = u.user_id
JOIN user_roles r ON r.role_id = ura.role_id AND r.role_name = 'renter'
WHERE EXISTS (
    SELECT 1
    FROM equipment e
    JOIN categories c ON c.category_id = e.category_id
    WHERE c.category_name = 'Photography'
)
AND NOT EXISTS (
    SELECT 1
    FROM equipment e
    JOIN categories c ON c.category_id = e.category_id
    WHERE c.category_name = 'Photography'
      AND NOT EXISTS (
          SELECT 1
          FROM bookings b
          WHERE b.renter_id = u.user_id
            AND b.equipment_id = e.equipment_id
            AND b.status IN ('paid', 'active', 'completed')
      )
);

-- 7. Above/below category price benchmarks using ANY and ALL.
SELECT e.equipment_id, e.title, e.daily_rate
FROM equipment e
WHERE e.daily_rate > ALL (
    SELECT e2.daily_rate
    FROM equipment e2
    JOIN categories c2 ON c2.category_id = e2.category_id
    WHERE c2.category_name = 'Photography'
);

SELECT e.equipment_id, e.title, e.daily_rate
FROM equipment e
WHERE e.daily_rate > ANY (
    SELECT e2.daily_rate
    FROM equipment e2
    JOIN categories c2 ON c2.category_id = e2.category_id
    WHERE c2.category_name = 'Photography'
);

-- 8. UNION and UNION ALL examples.
SELECT renter_id AS user_id FROM bookings
UNION
SELECT owner_id AS user_id FROM bookings;

SELECT renter_id AS user_id FROM bookings
UNION ALL
SELECT owner_id AS user_id FROM bookings;

-- 9. INTERSECT and EXCEPT are available in MySQL 8.0.31+ (including 8.0.46).
SELECT renter_id FROM bookings
INTERSECT
SELECT user_id FROM user_role_assignments ura
JOIN user_roles r ON r.role_id = ura.role_id
WHERE r.role_name = 'owner';

SELECT user_id FROM users
EXCEPT
SELECT renter_id FROM bookings;

-- 10. Aggregate, grouping, HAVING, COALESCE and ROUND.
SELECT c.category_name,
       COUNT(e.equipment_id) AS equipment_count,
       ROUND(AVG(e.daily_rate), 2) AS average_daily_rate,
       COALESCE(MIN(e.daily_rate), 0) AS lowest_daily_rate,
       COALESCE(MAX(e.daily_rate), 0) AS highest_daily_rate
FROM categories c
LEFT JOIN equipment e ON e.category_id = c.category_id
GROUP BY c.category_id, c.category_name
HAVING COUNT(e.equipment_id) >= 1
ORDER BY equipment_count DESC;

-- 11. Built-in function examples on RentMate data.
SELECT UPPER(full_name) AS uppercase_name,
       LOWER(email) AS lowercase_email,
       LENGTH(full_name) AS name_length,
       CONCAT(full_name, ' <', email, '>') AS display_name,
       SUBSTRING(email, 1, LOCATE('@', email) - 1) AS email_local_part,
       NOW() AS current_timestamp,
       CURDATE() AS current_date
FROM users
LIMIT 5;

SELECT booking_id,
       DATEDIFF(end_date, start_date) AS rental_days,
       DATE_ADD(start_date, INTERVAL 1 DAY) AS next_day,
       ROUND(total_amount, 2) AS rounded_total
FROM bookings;
