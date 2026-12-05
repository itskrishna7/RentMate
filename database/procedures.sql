USE rentmate;

DROP PROCEDURE IF EXISTS sp_book_equipment;
DROP PROCEDURE IF EXISTS sp_get_owner_earnings;
DROP PROCEDURE IF EXISTS sp_booking_report;

DELIMITER $$

CREATE PROCEDURE sp_book_equipment(
    IN p_renter_id BIGINT UNSIGNED,
    IN p_equipment_id BIGINT UNSIGNED,
    IN p_start_date DATE,
    IN p_end_date DATE,
    OUT p_booking_id BIGINT UNSIGNED
)
BEGIN
    DECLARE v_owner_id BIGINT UNSIGNED DEFAULT NULL;
    DECLARE v_daily_rate DECIMAL(10,2) DEFAULT NULL;
    DECLARE v_deposit DECIMAL(10,2) DEFAULT NULL;
    DECLARE v_availability VARCHAR(20) DEFAULT NULL;
    DECLARE v_renter_count INT DEFAULT 0;
    DECLARE v_conflict_count INT DEFAULT 0;
    DECLARE v_maintenance_count INT DEFAULT 0;
    DECLARE v_not_found BOOLEAN DEFAULT FALSE;

    DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_not_found = TRUE;
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    SET p_booking_id = NULL;

    IF p_start_date IS NULL OR p_end_date IS NULL
       OR p_start_date < CURDATE() OR p_end_date <= p_start_date THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Booking dates must be valid future dates';
    END IF;

    START TRANSACTION;
    SET @rentmate_actor_id = p_renter_id;

    SELECT owner_id, daily_rate, security_deposit, availability_status
    INTO v_owner_id, v_daily_rate, v_deposit, v_availability
    FROM equipment
    WHERE equipment_id = p_equipment_id
    FOR UPDATE;

    IF v_not_found OR v_owner_id IS NULL THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Equipment listing was not found';
    END IF;

    IF v_owner_id = p_renter_id THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Owners cannot book their own equipment';
    END IF;

    SELECT COUNT(*) INTO v_renter_count
    FROM users u
    JOIN user_role_assignments ura ON ura.user_id = u.user_id
    JOIN user_roles r ON r.role_id = ura.role_id
    WHERE u.user_id = p_renter_id
      AND u.status = 'active'
      AND r.role_name = 'renter';

    IF v_renter_count = 0 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'An active renter account is required';
    END IF;

    IF v_availability <> 'available' THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Equipment is not available for booking';
    END IF;

    SELECT COUNT(*) INTO v_conflict_count
    FROM bookings
    WHERE equipment_id = p_equipment_id
      AND status IN ('pending', 'approved', 'paid', 'active')
      AND start_date < p_end_date
      AND end_date > p_start_date;

    IF v_conflict_count > 0 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Equipment already has a booking in this date range';
    END IF;

    SELECT COUNT(*) INTO v_maintenance_count
    FROM equipment_maintenance
    WHERE equipment_id = p_equipment_id
      AND start_date < p_end_date
      AND COALESCE(end_date, '9999-12-31') > p_start_date;

    IF v_maintenance_count > 0 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Equipment is scheduled for maintenance in this date range';
    END IF;

    INSERT INTO bookings (
        equipment_id, renter_id, owner_id, start_date, end_date,
        daily_rate_snapshot, security_deposit_snapshot, total_amount, status
    )
    VALUES (
        p_equipment_id, p_renter_id, v_owner_id, p_start_date, p_end_date,
        v_daily_rate, v_deposit,
        fn_calculate_rental_cost(v_daily_rate, p_start_date, p_end_date, v_deposit),
        'pending'
    );

    SET p_booking_id = LAST_INSERT_ID();
    COMMIT;
END$$

CREATE PROCEDURE sp_get_owner_earnings(
    IN p_owner_id BIGINT UNSIGNED,
    IN p_from_date DATE,
    IN p_to_date DATE
)
BEGIN
    IF p_from_date IS NULL OR p_to_date IS NULL OR p_to_date < p_from_date THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Provide a valid inclusive report date range';
    END IF;

    SELECT u.user_id AS owner_id,
           u.full_name AS owner_name,
           COUNT(b.booking_id) AS completed_rentals,
           COALESCE(
               SUM(b.daily_rate_snapshot * DATEDIFF(b.end_date, b.start_date)),
               0.00
           ) AS rental_earnings
    FROM users u
    LEFT JOIN bookings b
      ON b.owner_id = u.user_id
     AND b.status = 'completed'
     AND b.end_date >= p_from_date
     AND b.end_date < DATE_ADD(p_to_date, INTERVAL 1 DAY)
     AND EXISTS (
         SELECT 1 FROM payments p
         WHERE p.booking_id = b.booking_id
           AND p.payment_status = 'completed'
     )
    WHERE u.user_id = p_owner_id
    GROUP BY u.user_id, u.full_name;
END$$

CREATE PROCEDURE sp_booking_report(
    IN p_from_date DATE,
    IN p_to_date DATE
)
BEGIN
    IF p_from_date IS NULL OR p_to_date IS NULL OR p_to_date < p_from_date THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Provide a valid inclusive report date range';
    END IF;

    SELECT b.booking_id, b.status, b.start_date, b.end_date,
           renter.full_name AS renter_name,
           owner.full_name AS owner_name,
           e.title AS equipment_title,
           b.total_amount
    FROM bookings b
    JOIN users renter ON renter.user_id = b.renter_id
    JOIN users owner ON owner.user_id = b.owner_id
    JOIN equipment e ON e.equipment_id = b.equipment_id
    WHERE b.start_date <= p_to_date
      AND b.end_date >= p_from_date
    ORDER BY b.start_date, b.booking_id;
END$$

DELIMITER ;

-- Example booking call (choose a non-overlapping future range):
-- SET @new_booking_id = NULL;
-- CALL sp_book_equipment(1, 1, '2026-12-10', '2026-12-12', @new_booking_id);
-- SELECT @new_booking_id AS created_booking_id;
--
-- Example reports:
-- CALL sp_get_owner_earnings(2, '2026-01-01', '2026-12-31');
-- CALL sp_booking_report('2026-01-01', '2026-12-31');
