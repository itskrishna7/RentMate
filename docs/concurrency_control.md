# Concurrency Control

## Preventing double bookings

`sp_book_equipment`:

1. Validates future half-open date interval `[start_date, end_date)`.
2. Locks the equipment row with `SELECT ... FOR UPDATE`.
3. Checks the active/pending reservation set and maintenance intervals.
4. Calculates the rate from the locked listing values and inserts a pending request.
5. Commits; on error, rolls back and resignal.

Since pending requests reserve the interval, a subsequent call for an overlapping interval is rejected. Two-session instructions are in `database/concurrency_control.sql`. The web route uses the procedure; do not rely on the listing page’s current-day availability view for a future date range.

## Locking and serializability

- InnoDB row locks protect the equipment record used as the per-item mutex.
- Shared/exclusive locks, basic and strict 2PL, lock duration, and two-session blocking are illustrated in the SQL script.
- InnoDB acquires intention locks as needed for multiple-granularity locking. Ordinary application booking code should not issue table locks.
- A precedence graph with a cycle demonstrates a non-conflict-serializable schedule; a serial order is acyclic.
- Strict 2PL retains write locks through commit/rollback.

## MVCC and alternatives

- InnoDB MVCC keeps consistent-read versions so readers and writers can often proceed concurrently.
- `FOR UPDATE` is a current locking read, used where a decision must serialize.
- Timestamp ordering and optimistic validation (read, validate, write phases) are theory/simulation topics in the SQL script. MySQL InnoDB does not expose timestamp ordering as the application's concurrency control.
- The application uses row locking rather than a custom timestamp/validation protocol.
