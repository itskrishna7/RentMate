USE rentmate;

-- Transaction basics, COMMIT, ROLLBACK, SAVEPOINT.
START TRANSACTION;
INSERT INTO notifications (user_id, title, message)
VALUES (1, 'Rollback demonstration', 'This notification will be rolled back.');
SELECT * FROM notifications WHERE title = 'Rollback demonstration';
ROLLBACK;

START TRANSACTION;
INSERT INTO notifications (user_id, title, message)
VALUES (1, 'Savepoint demonstration', 'This first row will be committed.');
SAVEPOINT before_second_notification;
INSERT INTO notifications (user_id, title, message)
VALUES (1, 'Savepoint demonstration', 'This second row will be removed.');
ROLLBACK TO SAVEPOINT before_second_notification;
COMMIT;

-- SET TRANSACTION applies to the next transaction.
SET TRANSACTION ISOLATION LEVEL READ COMMITTED;
START TRANSACTION;
SELECT booking_id, status FROM bookings WHERE booking_id = 1;
COMMIT;

-- The booking procedure contains START TRANSACTION, row locking, conflict checks,
-- insert and COMMIT. It rolls back and RESIGNALs on SQL exceptions.
-- Select a valid future range that does not overlap another reservation.
-- SET @booking_id = NULL;
-- CALL sp_book_equipment(1, 1, '2026-12-10', '2026-12-12', @booking_id);
-- SELECT @booking_id;

-- ACID mapping:
-- Atomicity: booking insert and its audit trigger either commit together or roll back.
-- Consistency: foreign keys, CHECK constraints, triggers, and booking procedure rules.
-- Isolation: FOR UPDATE serializes requests for the same equipment listing.
-- Durability: a successful COMMIT persists the booking in InnoDB.
