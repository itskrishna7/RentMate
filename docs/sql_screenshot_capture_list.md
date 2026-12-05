# SQL Screenshot Capture List

Save Workbench captures in `docs/`. Select the `rentmate` schema, show the query and its result grid, and keep passwords or other credentials out of screenshots.

Copy-ready queries for each capture are in [sql_screenshot_queries.md](./sql_screenshot_queries.md).

| Screenshot filename | Capture this result |
|---|---|
| `sql_01_database_counts.png` | `SELECT DATABASE()` and row counts for users, equipment, and bookings. This capture predates bookings 9 and 10; recapture for current counts. |
| `sql_02_booking_lifecycle.png` | Booking joined to equipment, renter, and owner; the DSLR Camera and Lenses booking should be `completed` |
| `sql_03_simulated_payment.png` | Payment for the new booking showing method `simulation` and status `completed` |
| `sql_04_return_record.png` | Return record showing condition `good` and the calculated damage/late charges |
| `sql_05_rental_history.png` | Rental-history row for the completed booking |
| `sql_06_review_record.png` | Review row showing the submitted 5-star rating and comment |
| `sql_07_smoke_test_views.png` | Smoke-test row counts and the result grids for the availability, active-bookings, owner-summary, payment-history, and equipment-report views |
| `sql_08_function_results.png` | Function results: rental cost `4000.00` and late charge `1000.00` |
| `sql_09_cursor_output.png` | Result from `CALL sp_owner_earnings_cursor()` |
| `sql_setup_available_equipment.png`, `sql_setup_renter_ids.png` | Setup query outputs used to choose equipment and a renter |
| `sql_10_conflict_checks_equipment9.png` | Equipment 9 date-range check captured before booking 9 was created |
| `sql_10_booking_created_equipment9.png` | Successful first equipment 9 booking call; `sql_10_booking_created_equipment9_duplicate_1.png` and `_duplicate_2.png` are identical copies |
| `sql_10_no_overlap_equipment5.png`, `sql_10_booking_created_equipment5.png`, `sql_10_duplicate_rejected_equipment5.png` | Earlier sequential conflict test: no overlap, first call succeeded, duplicate was rejected, and one row remained |
| `sql_11_shared_interval_setup.png` | Variables set for equipment 9 and the shared March 5–7, 2027 interval |
| `sql_11_booking_call_success.png`, `sql_11_booking_call_rejected_1644.png` | Successful call followed by Error 1644 for the same interval; this is sequential duplicate-prevention evidence |
| `sql_11_booking_verification.png` | Still needed: run the final `SELECT` separately and capture the one-row result |
| `sql_11_two_session_concurrency.png` | Still needed for a concurrency claim: show both distinct connections using the same fresh interval, with calls launched concurrently and their outcomes |

The current success and rejection screenshots are 47 seconds apart and do not show connection identities, so they support sequential duplicate prevention but not simultaneous concurrency. The database has one matching booking (ID 11); capture its result grid separately. Only label the evidence as a concurrency test if you rerun it in two distinct connections with a fresh, conflict-free interval and launch both calls concurrently.

The camera photo used for the listing is from Unsplash and is covered by the [Unsplash License](https://unsplash.com/license); Google Images results were not copied because a search result alone does not establish reuse rights.
