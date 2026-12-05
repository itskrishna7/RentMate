# RentMate Project Report

## Abstract

RentMate is a database-centered equipment rental platform for students, individuals, and local shops. Renters can discover listings and request a rental period; owners manage inventory and approve requests; administrators oversee users, complaints, and reports. Flask provides the web interface while MySQL 8.0 is the authority for relationships, integrity rules, transactions, and booking concurrency.

## Problem statement

People often need equipment for short periods but face high purchase costs and poor visibility into nearby rental options. Informal rental tracking makes availability, payments, hand-off history, and dispute resolution difficult. RentMate provides a shared listing and reservation workflow with auditable database records.

## Objectives

- Design a normalized relational schema with enforced referential integrity.
- Implement role-based rental, owner, and admin workflows.
- Prevent overlapping reservations with InnoDB transactions and row locks.
- Demonstrate DBMS, relational algebra, SQL, normalization, and concurrency concepts in executable scripts and documentation.

## Existing and proposed systems

An informal existing process may use phone messages, spreadsheets, or paper receipts, which can duplicate reservations and lose history. The proposed system centralizes equipment, booking, payment, return, review, complaint, and audit records in MySQL.

## Functional requirements

- Account registration/login, password hashing, and renter/owner/admin authorization.
- Search/filter listing inventory, view details/images, request and cancel eligible bookings.
- Owner listing create/update/delete, booking approval/rejection, and maintenance scheduling.
- Simulated payment, rental activation/return, late fee calculation, and reviews.
- Complaint submission/resolution, category/user administration, dashboards, and reports.

## Non-functional requirements

- Parameterized SQL, CSRF-protected forms, restricted database accounts, and hashed passwords.
- Consistent data through constraints and transactions.
- Responsive Bootstrap layouts; maintainable route/service/template separation.
- Explicit database errors and logs; no real payment credentials are collected.

## System architecture

```text
Browser (Bootstrap / Chart.js)
        -> Flask route blueprints
        -> domain services and parameterized connector calls
        -> MySQL 8.0 / InnoDB tables, routines, triggers, views
```

See `er_diagram.md`, `relational_schema.md`, and `normalization.md` for data design and `README.md` for installation.

The DBMS three-schema architecture is applied as follows:

- **External level:** renter, owner, and admin pages plus purpose-specific reporting views.
- **Conceptual level:** normalized relational entities, keys, relationships, and constraints in `create_tables.sql`.
- **Internal level:** InnoDB pages/indexes, row locks, redo/undo logging, and MVCC managed by MySQL.

Logical data independence is demonstrated by reports using views while underlying table details remain encapsulated. Physical data independence is provided by MySQL's storage/index layer; a compatible index/storage change need not alter the external pages.

The project uses DDL for schema, DML for application records, DCL for database-user grants, and TCL for transaction control. Interfaces include the Flask web app, SQL scripts through Workbench, and parameterized connector calls.

## Software and hardware

- Windows 10/11, Python 3.10+, MySQL Server 8.0.31+, MySQL Workbench, modern browser.
- MySQL Workbench is used to execute and inspect scripts; Flask uses `mysql-connector-python`.
- A typical development machine with 4 GB RAM and a few hundred MB free disk space is sufficient.

## Testing and results

`database/smoke_tests.sql` checks seeded row counts, view access, function results, and cursor output. Manual tests should cover duplicate email, invalid constraints, authorized/unauthorized role pages, successful and rejected booking requests, payment status transition, review uniqueness, complaint handling, and two simultaneous overlapping procedure calls.

Capture screenshots from MySQL Workbench and a browser after running the project; no screenshots are fabricated in this report.

## Conclusion and future enhancements

The project joins a practical rental workflow with relational integrity, stored SQL, reporting, and concurrency control. Future work could add real payment integration, email notifications, image object storage, owner verification, refunds/deposit release, and automated browser/integration tests.
