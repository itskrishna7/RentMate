USE rentmate;

DROP TRIGGER IF EXISTS bookings_before_insert;
DROP TRIGGER IF EXISTS bookings_before_update;
DROP TRIGGER IF EXISTS bookings_after_insert;
DROP TRIGGER IF EXISTS bookings_after_update;
DROP TRIGGER IF EXISTS payments_before_insert;
DROP TRIGGER IF EXISTS payments_before_update;
DROP TRIGGER IF EXISTS payments_after_insert;
DROP TRIGGER IF EXISTS payments_after_update;
DROP TRIGGER IF EXISTS equipment_before_delete;
DROP TRIGGER IF EXISTS maintenance_before_insert;
DROP TRIGGER IF EXISTS maintenance_before_update;

DELIMITER $$

CREATE TRIGGER bookings_before_insert
BEFORE INSERT ON bookings
FOR EACH ROW
BEGIN
    DECLARE v_equipment_owner BIGINT UNSIGNED DEFAULT NULL;
    DECLARE v_equipment_availability VARCHAR(20) DEFAULT NULL;
    DECLARE v_conflict_count INT DEFAULT 0;
    DECLARE v_maintenance_count INT DEFAULT 0;

    IF NEW.start_date IS NULL OR NEW.end_date IS NULL
       OR NEW.start_date < CURDATE() OR NEW.end_date <= NEW.start_date THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Booking dates must be valid future dates';
    END IF;

    SELECT owner_id, availability_status
    INTO v_equipment_owner, v_equipment_availability
    FROM equipment
    WHERE equipment_id = NEW.equipment_id;

    IF v_equipment_owner IS NULL OR NEW.owner_id <> v_equipment_owner THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Booking owner does not match the equipment owner';
    END IF;

    IF v_equipment_availability <> 'available' THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Equipment is not available for booking';
    END IF;

    IF NEW.renter_id = NEW.owner_id THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Owners cannot book their own equipment';
    END IF;

    IF NEW.status IN ('pending', 'approved', 'paid', 'active') THEN
        SELECT COUNT(*) INTO v_conflict_count
        FROM bookings b
        WHERE b.equipment_id = NEW.equipment_id
          AND b.status IN ('pending', 'approved', 'paid', 'active')
          AND b.start_date < NEW.end_date
          AND b.end_date > NEW.start_date;

        IF v_conflict_count > 0 THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'Equipment already has a booking in this date range';
        END IF;

        SELECT COUNT(*) INTO v_maintenance_count
        FROM equipment_maintenance m
        WHERE m.equipment_id = NEW.equipment_id
          AND m.start_date < NEW.end_date
          AND COALESCE(m.end_date, '9999-12-31') > NEW.start_date;

        IF v_maintenance_count > 0 THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'Equipment is scheduled for maintenance';
        END IF;
    END IF;
END$$

CREATE TRIGGER bookings_before_update
BEFORE UPDATE ON bookings
FOR EACH ROW
BEGIN
    DECLARE v_conflict_count INT DEFAULT 0;
    DECLARE v_maintenance_count INT DEFAULT 0;

    IF NEW.end_date <= NEW.start_date THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Booking end date must be later than start date';
    END IF;

    IF NEW.status IN ('pending', 'approved', 'paid', 'active')
       AND (
           NOT (OLD.equipment_id <=> NEW.equipment_id)
           OR NOT (OLD.start_date <=> NEW.start_date)
           OR NOT (OLD.end_date <=> NEW.end_date)
           OR OLD.status IN ('rejected', 'cancelled', 'completed')
       ) THEN
        SELECT COUNT(*) INTO v_conflict_count
        FROM bookings b
        WHERE b.equipment_id = NEW.equipment_id
          AND b.booking_id <> OLD.booking_id
          AND b.status IN ('pending', 'approved', 'paid', 'active')
          AND b.start_date < NEW.end_date
          AND b.end_date > NEW.start_date;

        IF v_conflict_count > 0 THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'Equipment already has a booking in this date range';
        END IF;

        SELECT COUNT(*) INTO v_maintenance_count
        FROM equipment_maintenance m
        WHERE m.equipment_id = NEW.equipment_id
          AND m.start_date < NEW.end_date
          AND COALESCE(m.end_date, '9999-12-31') > NEW.start_date;

        IF v_maintenance_count > 0 THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'Equipment is scheduled for maintenance';
        END IF;
    END IF;
END$$

CREATE TRIGGER bookings_after_insert
AFTER INSERT ON bookings
FOR EACH ROW
BEGIN
    INSERT INTO audit_logs (table_name, record_id, action, new_value, performed_by)
    VALUES (
        'bookings', NEW.booking_id, 'INSERT',
        JSON_OBJECT(
            'equipment_id', NEW.equipment_id,
            'renter_id', NEW.renter_id,
            'owner_id', NEW.owner_id,
            'start_date', NEW.start_date,
            'end_date', NEW.end_date,
            'status', NEW.status,
            'total_amount', NEW.total_amount
        ),
        COALESCE(@rentmate_actor_id, NEW.renter_id)
    );
END$$

CREATE TRIGGER bookings_after_update
AFTER UPDATE ON bookings
FOR EACH ROW
BEGIN
    IF NOT (OLD.status <=> NEW.status)
       OR NOT (OLD.start_date <=> NEW.start_date)
       OR NOT (OLD.end_date <=> NEW.end_date) THEN
        INSERT INTO audit_logs (table_name, record_id, action, old_value, new_value, performed_by)
        VALUES (
            'bookings', NEW.booking_id, 'UPDATE',
            JSON_OBJECT('status', OLD.status, 'start_date', OLD.start_date, 'end_date', OLD.end_date),
            JSON_OBJECT('status', NEW.status, 'start_date', NEW.start_date, 'end_date', NEW.end_date),
            COALESCE(@rentmate_actor_id, NEW.renter_id)
        );
    END IF;
END$$

CREATE TRIGGER payments_before_insert
BEFORE INSERT ON payments
FOR EACH ROW
BEGIN
    DECLARE v_booking_total DECIMAL(10,2) DEFAULT NULL;

    IF NEW.payment_status = 'completed' THEN
        SELECT total_amount INTO v_booking_total
        FROM bookings
        WHERE booking_id = NEW.booking_id;

        IF v_booking_total IS NULL OR NEW.amount <> v_booking_total THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'A completed payment must equal the booking total';
        END IF;
    END IF;
END$$

CREATE TRIGGER payments_before_update
BEFORE UPDATE ON payments
FOR EACH ROW
BEGIN
    DECLARE v_booking_total DECIMAL(10,2) DEFAULT NULL;

    IF NEW.payment_status = 'completed' THEN
        SELECT total_amount INTO v_booking_total
        FROM bookings
        WHERE booking_id = NEW.booking_id;

        IF v_booking_total IS NULL OR NEW.amount <> v_booking_total THEN
            SIGNAL SQLSTATE '45000'
                SET MESSAGE_TEXT = 'A completed payment must equal the booking total';
        END IF;
    END IF;
END$$

CREATE TRIGGER payments_after_insert
AFTER INSERT ON payments
FOR EACH ROW
BEGIN
    IF NEW.payment_status = 'completed' THEN
        UPDATE bookings
        SET status = 'paid'
        WHERE booking_id = NEW.booking_id AND status = 'approved';
    END IF;

    INSERT INTO audit_logs (table_name, record_id, action, new_value, performed_by)
    VALUES (
        'payments', NEW.payment_id, 'INSERT',
        JSON_OBJECT(
            'booking_id', NEW.booking_id,
            'amount', NEW.amount,
            'payment_status', NEW.payment_status,
            'transaction_reference', NEW.transaction_reference
        ),
        COALESCE(
            @rentmate_actor_id,
            (SELECT renter_id FROM bookings WHERE booking_id = NEW.booking_id)
        )
    );
END$$

CREATE TRIGGER payments_after_update
AFTER UPDATE ON payments
FOR EACH ROW
BEGIN
    IF NEW.payment_status = 'completed'
       AND OLD.payment_status <> 'completed' THEN
        UPDATE bookings
        SET status = 'paid'
        WHERE booking_id = NEW.booking_id AND status = 'approved';
    END IF;

    IF NOT (OLD.payment_status <=> NEW.payment_status)
       OR NOT (OLD.amount <=> NEW.amount) THEN
        INSERT INTO audit_logs (table_name, record_id, action, old_value, new_value, performed_by)
        VALUES (
            'payments', NEW.payment_id, 'UPDATE',
            JSON_OBJECT('amount', OLD.amount, 'payment_status', OLD.payment_status),
            JSON_OBJECT('amount', NEW.amount, 'payment_status', NEW.payment_status),
            COALESCE(
                @rentmate_actor_id,
                (SELECT renter_id FROM bookings WHERE booking_id = NEW.booking_id)
            )
        );
    END IF;
END$$

CREATE TRIGGER equipment_before_delete
BEFORE DELETE ON equipment
FOR EACH ROW
BEGIN
    DECLARE v_active_count INT DEFAULT 0;

    SELECT COUNT(*) INTO v_active_count
    FROM bookings
    WHERE equipment_id = OLD.equipment_id
      AND status IN ('pending', 'approved', 'paid', 'active');

    IF v_active_count > 0 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Cannot delete equipment with pending or active bookings';
    END IF;
END$$

CREATE TRIGGER maintenance_before_insert
BEFORE INSERT ON equipment_maintenance
FOR EACH ROW
BEGIN
    DECLARE v_booking_count INT DEFAULT 0;

    SELECT COUNT(*) INTO v_booking_count
    FROM bookings b
    WHERE b.equipment_id = NEW.equipment_id
      AND b.status IN ('pending', 'approved', 'paid', 'active')
      AND b.start_date < COALESCE(NEW.end_date, '9999-12-31')
      AND b.end_date > NEW.start_date;

    IF v_booking_count > 0 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Maintenance overlaps a pending or active booking';
    END IF;
END$$

CREATE TRIGGER maintenance_before_update
BEFORE UPDATE ON equipment_maintenance
FOR EACH ROW
BEGIN
    DECLARE v_booking_count INT DEFAULT 0;

    SELECT COUNT(*) INTO v_booking_count
    FROM bookings b
    WHERE b.equipment_id = NEW.equipment_id
      AND b.status IN ('pending', 'approved', 'paid', 'active')
      AND b.start_date < COALESCE(NEW.end_date, '9999-12-31')
      AND b.end_date > NEW.start_date;

    IF v_booking_count > 0 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Maintenance overlaps a pending or active booking';
    END IF;
END$$

DELIMITER ;
