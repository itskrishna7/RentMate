# Completion Checklist

Status definitions: **Implemented** = code or meaningful SQL example exists; **Theory/demo** = explained with a suitable simulation; **Capture** = user should run it and attach a real screenshot to the college report.

| Requirement | Implementation | Explanation / demo |
|---|---|---|
| DBMS fundamentals, environment, database languages | `docs/project_report.md`, `docs/sql_concepts.md` | Architecture and DDL/DML/DCL/TCL examples |
| Data models, schema/instance, three-schema architecture, independence | `docs/project_report.md` | External, conceptual, internal mapping and independence |
| ER entities, attributes, relationships, weak entity, cardinalities, specialization | `docs/er_diagram.md` | Mermaid ER diagram and mapping notes |
| Relational model, PK/FK/entity and referential integrity | `database/create_tables.sql` | `docs/relational_schema.md` |
| Relational algebra operations, joins, division, aggregation | `database/advanced_queries.sql` | `docs/relational_algebra.md` |
| ER-to-relational mappings | `docs/er_diagram.md` | Regular, weak, 1:1, 1:N, M:N, roles |
| FDs, closure, keys, prime/non-prime attributes | `docs/normalization.md` | Rental relation examples and closures |
| 1NF, 2NF, 3NF, BCNF | `docs/normalization.md` | Stepwise decomposition |
| MVD, 4NF, join dependency, 5NF | `docs/normalization.md` | Independent image/maintenance and conditional JD example |
| DDL, types, schema changes, DML | `database/sql_practicals.sql` | Disposable demo table |
| Constraints and invalid inputs | `database/constraints.sql` | Valid statements and commented expected failures |
| Retrieval predicates, functions, joins, subqueries | `database/advanced_queries.sql` | Executable query examples |
| Views | `database/views.sql` | `database/smoke_tests.sql` |
| SQL assertions / MySQL limitation | `database/assertions_documentation.sql` | `docs/assertions.md`; theoretical syntax commented |
| Triggers and audit | `database/triggers.sql` | Booking/payment guards and audit logs |
| Stored procedures/functions | `database/procedures.sql`, `database/functions.sql` | Smoke tests and report procedures |
| Cursor | `database/cursors.sql` | `CALL sp_owner_earnings_cursor()` |
| DB users and permissions | `database/users_permissions.sql` | Edit password placeholders before running |
| Flask auth, hash, sessions, role authorization | `routes/auth_routes.py`, `auth.py` | Browser registration/login |
| Equipment/booking/payment/return/review/complaints | `routes/`, `services/` | Manual workflow tests |
| Transactions and ACID | `database/transactions.sql` | `docs/transactions.md` |
| Serializability, recoverability, 2PL, MVCC | `database/concurrency_control.sql` | `docs/concurrency_control.md`; two sessions |
| Timestamp ordering and validation | `database/concurrency_control.sql` | Labeled theory/simulation, not claimed as InnoDB |
| Lock granularity / intention locks | `database/concurrency_control.sql` | InnoDB lock notes |
| Prevent overlapping bookings | `database/procedures.sql`, `database/triggers.sql` | Two concurrent procedure calls |
| Responsive UI and charts | `templates/`, `static/` | Browser verification required |
| Python tests / role checks | `tests/test_app.py` | `python -m unittest discover -v` |
| Screenshots of app and SQL | To be captured by user after execution | Do not claim until captured |

## Local verification still required

The project files are prepared, but the complete Flask app and Phase 3/4 SQL must be run against the user's local MySQL instance. Follow `README.md`, then record actual results/screenshots. Do not mark the two-session test complete until it has been run with separate connections.
