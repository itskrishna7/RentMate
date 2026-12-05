USE rentmate;

-- SESSION A / SESSION B instructions are demonstrations; do not run both blocks
-- in one Workbench tab. Open two connections to the same RentMate database.

-- Strict 2PL / exclusive row lock: Session A
-- START TRANSACTION;
-- SELECT equipment_id, availability_status
-- FROM equipment WHERE equipment_id = 1 FOR UPDATE;
-- UPDATE equipment SET availability_status = 'maintenance' WHERE equipment_id = 1;
-- -- The exclusive lock is retained until COMMIT or ROLLBACK.
-- COMMIT;

-- Shared lock: Session A (MySQL 8.0 syntax)
-- START TRANSACTION;
-- SELECT equipment_id, title FROM equipment WHERE equipment_id = 1 FOR SHARE;
-- COMMIT;

-- InnoDB uses intention locks at table level and record locks for indexed rows.
-- IS/IX are normally acquired by the engine; application SQL should not manually
-- request table-level locks for ordinary booking operations.

-- MVCC consistent-read demonstration:
-- Session A:
-- SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;
-- START TRANSACTION;
-- SELECT COUNT(*) FROM audit_logs WHERE table_name = 'mvcc_demo';
-- Session B inserts and commits one audit row where table_name = 'mvcc_demo'.
-- SELECT COUNT(*) FROM audit_logs WHERE table_name = 'mvcc_demo';
-- A consistent read sees the same snapshot in this transaction.
-- COMMIT;
-- Session B:
-- START TRANSACTION;
-- INSERT INTO audit_logs (table_name, action, new_value)
-- VALUES ('mvcc_demo', 'INSERT', JSON_OBJECT('demo', TRUE));
-- COMMIT;
-- Clean up the demonstration row after Session A commits:
-- DELETE FROM audit_logs WHERE table_name = 'mvcc_demo';

-- Locking read demonstration:
-- Session A: START TRANSACTION;
-- Session A: SELECT * FROM equipment WHERE equipment_id = 1 FOR UPDATE;
-- Session B: UPDATE equipment SET equipment_id = equipment_id WHERE equipment_id = 1;
-- Session B waits until Session A ends its transaction.
-- Session A: ROLLBACK;

-- Double-book test: execute the same CALL concurrently in two sessions.
-- Exactly one call can reserve equipment 1 for this date interval; the other
-- waits for the equipment row and then receives an overlap error.
-- SET @booking_id = NULL;
-- CALL sp_book_equipment(1, 1, '2026-12-10', '2026-12-12', @booking_id);
-- SELECT @booking_id;

-- Timestamp ordering (theory, not implemented as MySQL's concurrency algorithm):
-- Each transaction receives TS(T). For each data item X store read_TS(X), write_TS(X).
-- Reject read_T(X) if TS(T) < write_TS(X); reject write_T(X) if
-- TS(T) < read_TS(X) or TS(T) < write_TS(X). InnoDB uses MVCC and locks instead.

-- Validation-based optimistic concurrency (theory/simulation):
-- Read phase: read rows and remember read/write sets.
-- Validation phase: reject if another committed transaction changed a conflicting row.
-- Write phase: apply writes atomically only after successful validation.
-- RentMate uses the simpler per-equipment row lock for booking conflicts.

-- Schedule example:
-- S = R1(A), W1(A), R2(B), W2(B), R2(A), W2(A), R1(B), W1(B)
-- Conflicts on A add edge T1->T2; conflicts on B add edge T2->T1.
-- The precedence graph has a cycle, so S is not conflict-serializable.
-- A serial T1;T2 schedule has no cycle.
-- Recoverable schedules commit a reader only after the transaction it read from
-- commits; cascadeless schedules avoid reading uncommitted values; strict schedules
-- also prevent overwriting uncommitted values.
