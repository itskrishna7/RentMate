# RentMate

RentMate is a Flask/MySQL equipment rental project built to demonstrate relational database design, integrity constraints, transactions, concurrency control, and role-based workflows.

## Features

- Renter, owner, and admin roles with hashed passwords and Flask sessions.
- Searchable equipment listings, owner listing management, images, categories, and maintenance windows.
- Transactional booking requests with MySQL row locking to prevent overlapping reservations.
- Owner approval, simulated payment, rental start/return, late fees, and reviews.
- Complaints, admin moderation, reporting views, and Chart.js dashboards.
- Database examples for DDL/DML, joins, relational algebra, normalization, views, triggers, stored routines, cursors, transactions, permissions, assertions, and concurrency.

Payments are simulated; no card, UPI, or external payment provider is contacted.

## Requirements

- MySQL Server 8.0.31 or newer (the project targets MySQL 8.0.46)
- Python 3.10 or newer
- MySQL Workbench (recommended for running the scripts)

## Database installation

In MySQL Workbench, open each SQL file and execute the full script in this order:

1. `database/create_database.sql`
2. `database/create_tables.sql`
3. `database/insert_sample_data.sql`
4. `database/phase_3_migration.sql`
5. `database/functions.sql`
6. `database/triggers.sql`
7. `database/procedures.sql`
8. `database/cursors.sql`
9. `database/views.sql`

`create_tables.sql` drops and recreates the RentMate tables; do not rerun it after adding project data. For an existing Phase 2/3 database, do not repeat steps 1–3. Run the migration and reinstall routines/views as needed; `CREATE OR REPLACE VIEW` and the stored-object scripts replace their objects.

Optional demonstrations:

- `database/advanced_queries.sql`
- `database/sql_practicals.sql`
- `database/transactions.sql`
- `database/concurrency_control.sql` (two-session examples are comments/instructions)
- `database/assertions_documentation.sql` (theoretical assertion syntax is commented out)
- `database/users_permissions.sql` (edit both password placeholders before running)
- `database/constraints.sql` (contains valid examples; invalid examples are commented out)
- `database/smoke_tests.sql` (read-only checks plus the temporary-result cursor demonstration)

For MySQL 8.0, execute SQL scripts through Workbench; the `SOURCE` command shown in some CLI tutorials is a MySQL command-line client command, not a Workbench SQL statement.

## Application installation on Windows PowerShell

From `D:\Project\RentMate`:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env`:

1. Set `FLASK_SECRET_KEY` to a long random value.
2. Set `MYSQL_PASSWORD` to the password for the MySQL account used by Flask.
3. Before running `database/users_permissions.sql`, replace its two password placeholders with strong, unique passwords. Set `MYSQL_USER`/`MYSQL_PASSWORD` to `rentmate_app` and its password.

Start the app:

```powershell
python app.py
```

Open `http://127.0.0.1:5000`.

Run the app tests with `python -m unittest discover -v`.

The app requires the SQL objects above, especially `sp_book_equipment`, `fn_late_return_charge`, and the availability/reporting views. The default sample rows use `SAMPLE_HASH`, which is not a usable password; register a new account through the app.

To create an administrator, register an account first and run the following in Workbench, replacing the email:

```sql
INSERT INTO user_role_assignments (user_id, role_id)
SELECT u.user_id, r.role_id
FROM users u
JOIN user_roles r ON r.role_name = 'admin'
WHERE u.email = 'your-admin-email@example.com';
```

Registration is intentionally limited to renter and owner roles.

## Project map

- `app.py`, `config.py`, `db.py`, `auth.py`: Flask application, configuration, SQL connections, access control
- `routes/`: authentication, renter, owner, admin, equipment, and booking endpoints
- `services/`: booking, payment, and image-handling workflows
- `database/`: schema, sample data, constraints, views, triggers, stored routines, and DBMS demonstrations
- `templates/`, `static/`: Bootstrap pages, CSS, JavaScript, and uploaded equipment images
- `docs/`: project synopsis and report, ER diagram, schema, normalization, relational algebra, assertions, transactions, and concurrency explanations

## Security notes

- All application SQL uses parameter placeholders.
- Passwords use Werkzeug password hashing; plaintext passwords are never stored.
- The booking route calls a transaction-owning stored procedure rather than relying on a frontend availability check.
- Forms use CSRF protection; uploads have a 5 MB limit and an extension allow-list.
- The local Flask server is for development. Do not expose it directly to the public internet.

## Validation

Run database scripts in the order above. Verify with:

```sql
USE rentmate;
SELECT COUNT(*) AS users FROM users;
SELECT COUNT(*) AS equipment_items FROM equipment;
SELECT COUNT(*) AS bookings FROM bookings;
```

The demonstration sample data initially contains five users, four equipment listings, and two bookings. More manual checks are in `database/smoke_tests.sql`.

See `docs/completion_checklist.md` for the topic-to-file map and tests to capture for the college report.
