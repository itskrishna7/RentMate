USE rentmate;

DROP PROCEDURE IF EXISTS sp_owner_earnings_cursor;

DELIMITER $$

CREATE PROCEDURE sp_owner_earnings_cursor()
BEGIN
    DECLARE v_done BOOLEAN DEFAULT FALSE;
    DECLARE v_owner_id BIGINT UNSIGNED;
    DECLARE v_owner_name VARCHAR(100);
    DECLARE v_earnings DECIMAL(12,2);

    DECLARE owner_cursor CURSOR FOR
        SELECT u.user_id,
               u.full_name,
               COALESCE(SUM(
                   CASE WHEN b.status = 'completed'
                        AND EXISTS (
                            SELECT 1 FROM payments p
                            WHERE p.booking_id = b.booking_id
                              AND p.payment_status = 'completed'
                        )
                   THEN b.daily_rate_snapshot * DATEDIFF(b.end_date, b.start_date)
                   ELSE 0 END
               ), 0.00) AS rental_earnings
        FROM users u
        JOIN user_role_assignments ura ON ura.user_id = u.user_id
        JOIN user_roles r ON r.role_id = ura.role_id AND r.role_name = 'owner'
        LEFT JOIN bookings b ON b.owner_id = u.user_id
        GROUP BY u.user_id, u.full_name
        ORDER BY u.user_id;

    DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_done = TRUE;

    DROP TEMPORARY TABLE IF EXISTS tmp_owner_earnings;
    CREATE TEMPORARY TABLE tmp_owner_earnings (
        owner_id BIGINT UNSIGNED NOT NULL,
        owner_name VARCHAR(100) NOT NULL,
        rental_earnings DECIMAL(12,2) NOT NULL
    );

    OPEN owner_cursor;

    owner_loop: LOOP
        FETCH owner_cursor INTO v_owner_id, v_owner_name, v_earnings;

        IF v_done THEN
            LEAVE owner_loop;
        END IF;

        INSERT INTO tmp_owner_earnings (owner_id, owner_name, rental_earnings)
        VALUES (v_owner_id, v_owner_name, v_earnings);
    END LOOP;

    CLOSE owner_cursor;

    SELECT owner_id, owner_name, rental_earnings
    FROM tmp_owner_earnings
    ORDER BY rental_earnings DESC, owner_id;

    DROP TEMPORARY TABLE tmp_owner_earnings;
END$$

DELIMITER ;

-- Run with: CALL sp_owner_earnings_cursor();
