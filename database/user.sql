CREATE USER IF NOT EXISTS 'rentmate_app'@'localhost'
    IDENTIFIED BY 'Sund@rdip56277';
ALTER USER 'rentmate_app'@'localhost'
    IDENTIFIED BY 'Sund@rdip56277';
GRANT SELECT, INSERT, UPDATE, DELETE, EXECUTE
    ON rentmate.* TO 'rentmate_app'@'localhost';

CREATE USER IF NOT EXISTS 'rentmate_app'@'127.0.0.1'
    IDENTIFIED BY 'Sund@rdip56277';
ALTER USER 'rentmate_app'@'127.0.0.1'
    IDENTIFIED BY 'Sund@rdip56277';
GRANT SELECT, INSERT, UPDATE, DELETE, EXECUTE
    ON rentmate.* TO 'rentmate_app'@'127.0.0.1';