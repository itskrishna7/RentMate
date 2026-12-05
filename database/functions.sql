USE rentmate;

DROP FUNCTION IF EXISTS fn_calculate_rental_cost;
DROP FUNCTION IF EXISTS fn_late_return_charge;

DELIMITER $$

CREATE FUNCTION fn_calculate_rental_cost(
    p_daily_rate DECIMAL(10,2),
    p_start_date DATE,
    p_end_date DATE,
    p_security_deposit DECIMAL(10,2)
)
RETURNS DECIMAL(12,2)
DETERMINISTIC
NO SQL
BEGIN
    IF p_daily_rate IS NULL OR p_daily_rate <= 0
       OR p_security_deposit IS NULL OR p_security_deposit < 0
       OR p_start_date IS NULL OR p_end_date IS NULL
       OR p_end_date <= p_start_date THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Invalid rental rate, deposit, or date range';
    END IF;

    RETURN p_daily_rate * DATEDIFF(p_end_date, p_start_date) + p_security_deposit;
END$$

CREATE FUNCTION fn_late_return_charge(
    p_daily_rate DECIMAL(10,2),
    p_due_date DATE,
    p_returned_at DATETIME
)
RETURNS DECIMAL(12,2)
DETERMINISTIC
NO SQL
BEGIN
    IF p_daily_rate IS NULL OR p_daily_rate <= 0
       OR p_due_date IS NULL OR p_returned_at IS NULL THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Invalid rate or return date';
    END IF;

    RETURN p_daily_rate * GREATEST(DATEDIFF(DATE(p_returned_at), p_due_date), 0);
END$$

DELIMITER ;

-- Example:
-- SELECT fn_calculate_rental_cost(500.00, '2026-12-05', '2026-12-07', 3000.00);
-- Expected: 4000.00
