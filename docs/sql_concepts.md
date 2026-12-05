# SQL Concepts and Demonstrations

SQL practice scripts:

- `database/create_database.sql`, `create_tables.sql`: MySQL data types, CREATE DATABASE/TABLE, keys, foreign keys, defaults, and checks.
- `database/sql_practicals.sql`: safe demo-table CREATE, ALTER, RENAME, TRUNCATE, DROP, INSERT, UPDATE, DELETE and retrieval predicates.
- `database/constraints.sql`: valid and commented invalid inputs.
- `database/advanced_queries.sql`: joins, nested/correlated subqueries, EXISTS/NOT EXISTS, ANY/ALL, UNION, UNION ALL, INTERSECT, EXCEPT, grouping, aggregate and built-in functions.
- `database/views.sql`: reporting views.
- `database/triggers.sql`, `functions.sql`, `procedures.sql`, `cursors.sql`: stored program examples.
- `database/users_permissions.sql`: restricted app and report accounts.

`CREATE ASSERTION` is standard-SQL theory only; MySQL 8.0 does not support it. Use the supported checks, triggers, and locking transaction documented in `assertions.md`.

SQL language groups in this project: DDL (`CREATE`, `ALTER`, `DROP`, `TRUNCATE`), DML (`INSERT`, `UPDATE`, `DELETE`), DQL (`SELECT`), DCL (`GRANT`, `REVOKE`), and TCL (`START TRANSACTION`, `COMMIT`, `ROLLBACK`, `SAVEPOINT`).

MySQL's `INTERSECT` and `EXCEPT` are supported starting in 8.0.31. Do not substitute PostgreSQL-specific syntax or tools such as pgAdmin for this MySQL database.

`views.sql` demonstrates `CREATE OR REPLACE VIEW` and an updatable simple view. Remove a view with `DROP VIEW IF EXISTS view_name;` after confirming no dependent view or application query relies on it.
