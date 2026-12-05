USE rentmate;

-- A simple single-table view is generally updatable; WITH CHECK OPTION keeps
-- changes made through this view within its predicate.
CREATE OR REPLACE VIEW owner_equipment_simple_view AS
SELECT equipment_id, owner_id, title, daily_rate, availability_status
FROM equipment
WHERE availability_status <> 'inactive'
WITH CHECK OPTION;

CREATE OR REPLACE VIEW available_equipment_view AS
SELECT
    e.equipment_id,
    e.category_id,
    e.title,
    e.brand,
    e.model,
    e.description,
    c.category_name,
    e.daily_rate,
    e.security_deposit,
    e.condition_status,
    e.location,
    e.owner_id,
    e.created_at,
    u.full_name AS owner_name,
    (SELECT i.image_path
     FROM equipment_images i
     WHERE i.equipment_id = e.equipment_id AND i.is_primary = TRUE
     ORDER BY i.image_id
     LIMIT 1) AS primary_image
FROM equipment e
JOIN categories c ON c.category_id = e.category_id
JOIN users u ON u.user_id = e.owner_id
WHERE e.availability_status = 'available'
  AND NOT EXISTS (
      SELECT 1
      FROM bookings b
      WHERE b.equipment_id = e.equipment_id
        AND b.status IN ('pending', 'approved', 'paid', 'active')
        AND b.start_date < DATE_ADD(CURDATE(), INTERVAL 1 DAY)
        AND b.end_date > CURDATE()
  )
  AND NOT EXISTS (
      SELECT 1
      FROM equipment_maintenance m
      WHERE m.equipment_id = e.equipment_id
        AND m.start_date < DATE_ADD(CURDATE(), INTERVAL 1 DAY)
        AND COALESCE(m.end_date, '9999-12-31') > CURDATE()
  );

CREATE OR REPLACE VIEW active_bookings_view AS
SELECT
    b.booking_id,
    b.equipment_id,
    e.title AS equipment_title,
    b.renter_id,
    renter.full_name AS renter_name,
    b.owner_id,
    owner.full_name AS owner_name,
    b.start_date,
    b.end_date,
    b.total_amount,
    b.status,
    b.created_at
FROM bookings b
JOIN equipment e ON e.equipment_id = b.equipment_id
JOIN users renter ON renter.user_id = b.renter_id
JOIN users owner ON owner.user_id = b.owner_id
WHERE b.status IN ('approved', 'paid', 'active');

CREATE OR REPLACE VIEW owner_rental_summary_view AS
SELECT
    owner.user_id AS owner_id,
    owner.full_name AS owner_name,
    COALESCE(listings.listed_equipment, 0) AS listed_equipment,
    COALESCE(rentals.completed_rentals, 0) AS completed_rentals,
    COALESCE(rentals.rental_earnings, 0.00) AS rental_earnings
FROM users owner
JOIN user_role_assignments ura ON ura.user_id = owner.user_id
JOIN user_roles r ON r.role_id = ura.role_id AND r.role_name = 'owner'
LEFT JOIN (
    SELECT owner_id, COUNT(*) AS listed_equipment
    FROM equipment
    GROUP BY owner_id
) listings ON listings.owner_id = owner.user_id
LEFT JOIN (
    SELECT
        b.owner_id,
        COUNT(*) AS completed_rentals,
        SUM(b.daily_rate_snapshot * DATEDIFF(b.end_date, b.start_date)) AS rental_earnings
    FROM bookings b
    WHERE b.status = 'completed'
      AND EXISTS (
          SELECT 1
          FROM payments p
          WHERE p.booking_id = b.booking_id
            AND p.payment_status = 'completed'
      )
    GROUP BY b.owner_id
) rentals ON rentals.owner_id = owner.user_id;

CREATE OR REPLACE VIEW payment_history_view AS
SELECT
    p.payment_id,
    p.booking_id,
    p.amount,
    p.payment_method,
    p.payment_status,
    p.transaction_reference,
    p.paid_at,
    b.renter_id,
    renter.full_name AS renter_name,
    b.owner_id,
    owner.full_name AS owner_name,
    e.equipment_id,
    e.title AS equipment_title
FROM payments p
JOIN bookings b ON b.booking_id = p.booking_id
JOIN equipment e ON e.equipment_id = b.equipment_id
JOIN users renter ON renter.user_id = b.renter_id
JOIN users owner ON owner.user_id = b.owner_id;

CREATE OR REPLACE VIEW equipment_rental_report_view AS
SELECT
    e.equipment_id,
    e.title,
    c.category_name,
    e.owner_id,
    owner.full_name AS owner_name,
    e.daily_rate,
    COALESCE(rental_stats.booking_count, 0) AS booking_count,
    COALESCE(rental_stats.completed_count, 0) AS completed_count,
    COALESCE(rental_stats.gross_rent, 0.00) AS gross_rent,
    COALESCE(review_stats.average_rating, 0.00) AS average_rating
FROM equipment e
JOIN categories c ON c.category_id = e.category_id
JOIN users owner ON owner.user_id = e.owner_id
LEFT JOIN (
    SELECT
        equipment_id,
        COUNT(*) AS booking_count,
        SUM(status = 'completed') AS completed_count,
        SUM(CASE WHEN status = 'completed'
                 THEN daily_rate_snapshot * DATEDIFF(end_date, start_date)
                 ELSE 0 END) AS gross_rent
    FROM bookings
    GROUP BY equipment_id
) rental_stats ON rental_stats.equipment_id = e.equipment_id
LEFT JOIN (
    SELECT equipment_id, AVG(rating) AS average_rating
    FROM reviews
    GROUP BY equipment_id
) review_stats ON review_stats.equipment_id = e.equipment_id;
