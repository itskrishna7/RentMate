USE rentmate;

-- Set strong, unique passwords before running these CREATE USER statements.
-- Do not use the placeholders literally and do not grant application accounts global privileges.
CREATE USER IF NOT EXISTS 'rentmate_app'@'127.0.0.1'
    IDENTIFIED BY 'Sund@rdip56277';
GRANT SELECT, INSERT, UPDATE, DELETE, EXECUTE
    ON rentmate.* TO 'rentmate_app'@'127.0.0.1';

CREATE USER IF NOT EXISTS 'rentmate_report'@'127.0.0.1'
    IDENTIFIED BY 'Mint@56277';
GRANT SELECT ON rentmate.* TO 'rentmate_report'@'127.0.0.1';

SHOW GRANTS FOR 'rentmate_app'@'127.0.0.1';
SHOW GRANTS FOR 'rentmate_report'@'127.0.0.1';

-- Demonstration only: revoke write capability while retaining query access.
-- REVOKE INSERT, UPDATE, DELETE ON rentmate.* FROM 'rentmate_report'@'127.0.0.1';
