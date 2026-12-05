# Transactions and ACID

RentMate uses InnoDB transactions for operations that change related rows. The booking procedure owns its transaction, locks the equipment record, inserts the booking, and writes its audit record through a trigger. If any statement fails, its exception handler rolls back and resignal the failure.

## ACID

- **Atomicity:** booking plus trigger-generated audit log commit or roll back together.
- **Consistency:** foreign keys, CHECK constraints, triggers, and stored procedure validation preserve the declared rules.
- **Isolation:** `SELECT ... FOR UPDATE` serializes reservations for one equipment row; InnoDB MVCC provides consistent reads.
- **Durability:** InnoDB persists committed transactions subject to server/storage durability settings.

## Transaction states

A transaction moves through active execution, partially committed (its last statement ran but commit is not yet durable), committed, failed, and aborted/rolled-back states. In the booking workflow a SQL error moves the active transaction to the rollback path; successful `COMMIT` moves it to committed.

## State and control statements

`database/transactions.sql` demonstrates `START TRANSACTION`, `COMMIT`, `ROLLBACK`, `SAVEPOINT`, `ROLLBACK TO SAVEPOINT`, and `SET TRANSACTION ISOLATION LEVEL`.

Example:

```sql
START TRANSACTION;
INSERT INTO notifications (user_id, title, message)
VALUES (1, 'Example', 'This can be rolled back.');
ROLLBACK;
```

## Schedule concepts

- A serial schedule runs one complete transaction before another.
- A concurrent schedule interleaves operations.
- Conflict serializability is tested with a precedence graph; a cycle means not conflict-serializable.
- View serializability preserves reads-from and final writes; it is more general than conflict serializability.
- Recoverable schedules commit readers only after the transaction they read from commits.
- Cascadeless schedules avoid reading uncommitted values.
- Strict schedules also prevent reads/writes of items written by an uncommitted transaction.
- View serializability preserves the same reads-from relationships and final writes as a serial order; some view-serializable schedules are not conflict-serializable.

The schedule and two-session examples are documented in `database/concurrency_control.sql`. Booking workflow SQL is in `database/procedures.sql`; Python calls the stored procedure in `services/booking_service.py`.
