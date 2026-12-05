-- Constraint demonstrations for RentMate
USE rentmate;

-- Valid rows already satisfy:
-- * user email uniqueness
-- * positive equipment rental price
-- * non-negative security deposit
-- * end date not earlier than start date
-- * rating from 1 to 5

-- VALID EXAMPLE
INSERT INTO users (full_name, email, password_hash, phone)
VALUES ('Valid User', 'valid.constraint@example.com', 'SAMPLE_HASH', '9876543220');

INSERT INTO equipment
(owner_id, category_id, title, daily_rate, security_deposit, availability_status)
VALUES
( (SELECT user_id FROM users WHERE email='meera@example.com'),
 (SELECT category_id FROM categories WHERE category_name='Tools'),
 'Constraint Demo Tool', 100.00, 500.00, 'available');

-- INVALID EXAMPLES
-- Each statement below should fail. Run them independently to observe MySQL errors.
-- Uncomment one statement at a time.

-- Duplicate email: violates uq_users_email
-- INSERT INTO users (full_name, email, password_hash)
-- VALUES ('Duplicate Email', 'aarav@example.com', 'SAMPLE_HASH');

-- Non-positive rental price: violates chk_equipment_daily_rate
-- INSERT INTO equipment (owner_id, category_id, title, daily_rate)
-- VALUES (5, 1, 'Invalid Price', 0);

-- End before start: violates chk_booking_dates
-- INSERT INTO bookings
-- (equipment_id, renter_id, owner_id, start_date, end_date,
--  daily_rate_snapshot, security_deposit_snapshot, total_amount)
-- VALUES
-- (1, 1, 2, '2026-12-10', '2026-12-09', 500.00, 3000.00, 2000.00);

-- Invalid review rating: violates chk_review_rating
-- INSERT INTO reviews (booking_id, renter_id, equipment_id, rating)
-- VALUES (1, 1, 1, 6);
