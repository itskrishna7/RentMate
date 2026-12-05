from datetime import date

from flask import Blueprint, flash, redirect, request, session, url_for
from mysql.connector import Error as MySQLError

from auth import login_required, roles_required
from db import execute, fetch_one, get_connection
from services.booking_service import create_booking
from services.payment_service import complete_simulated_payment

booking_bp = Blueprint("booking", __name__)


@booking_bp.post("/equipment/<int:equipment_id>/book")
@roles_required("renter")
def book(equipment_id: int):
    try:
        start_date = date.fromisoformat(request.form.get("start_date", ""))
        end_date = date.fromisoformat(request.form.get("end_date", ""))
        booking_id = create_booking(session["user_id"], equipment_id, start_date, end_date)
    except ValueError as error:
        flash(str(error) or "Enter valid booking dates.", "danger")
        return redirect(url_for("equipment.detail", equipment_id=equipment_id))
    except MySQLError as error:
        flash(error.msg or "Booking could not be completed.", "danger")
        return redirect(url_for("equipment.detail", equipment_id=equipment_id))
    flash(f"Booking request #{booking_id} submitted for owner approval.", "success")
    return redirect(url_for("renter.bookings"))


@booking_bp.post("/bookings/<int:booking_id>/pay")
@roles_required("renter")
def pay(booking_id: int):
    try:
        complete_simulated_payment(booking_id, session["user_id"])
    except ValueError as error:
        flash(str(error), "danger")
    except MySQLError as error:
        flash(error.msg or "Payment could not be completed.", "danger")
    else:
        flash("Simulated payment completed successfully.", "success")
    return redirect(url_for("renter.bookings"))


@booking_bp.post("/bookings/<int:booking_id>/cancel")
@roles_required("renter")
def cancel(booking_id: int):
    try:
        with get_connection() as connection:
            cursor = connection.cursor()
            try:
                cursor.execute("SET @rentmate_actor_id = %s", (session["user_id"],))
                cursor.execute(
                    """
                    UPDATE bookings SET status = 'cancelled'
                    WHERE booking_id = %s AND renter_id = %s AND status = 'pending'
                    """,
                    (booking_id, session["user_id"]),
                )
                connection.commit()
                changed = cursor.rowcount
            finally:
                cursor.close()
    except MySQLError as error:
        flash(error.msg or "Booking could not be cancelled.", "danger")
    else:
        flash("Booking cancelled." if changed else "Only your pending bookings can be cancelled.",
              "success" if changed else "warning")
    return redirect(url_for("renter.bookings"))


@booking_bp.post("/bookings/<int:booking_id>/start")
@roles_required("renter")
def start(booking_id: int):
    try:
        with get_connection() as connection:
            cursor = connection.cursor()
            try:
                cursor.execute("SET @rentmate_actor_id = %s", (session["user_id"],))
                cursor.execute(
                    """
                    UPDATE bookings SET status = 'active'
                    WHERE booking_id = %s AND renter_id = %s
                      AND status = 'paid' AND start_date <= CURDATE()
                    """,
                    (booking_id, session["user_id"]),
                )
                connection.commit()
                changed = cursor.rowcount
            finally:
                cursor.close()
    except MySQLError as error:
        flash(error.msg or "Rental could not be started.", "danger")
    else:
        flash("Rental started." if changed else "Only a paid booking starting today or earlier can be started.",
              "success" if changed else "warning")
    return redirect(url_for("renter.bookings"))


@booking_bp.post("/bookings/<int:booking_id>/return")
@roles_required("renter")
def confirm_return(booking_id: int):
    condition = request.form.get("condition_status", "")
    if condition not in {"excellent", "good", "fair", "damaged"}:
        flash("Choose the equipment condition.", "danger")
        return redirect(url_for("renter.bookings"))

    try:
        with get_connection() as connection:
            cursor = connection.cursor(dictionary=True)
            try:
                connection.start_transaction()
                cursor.execute(
                    """
                    SELECT booking_id, equipment_id, renter_id, owner_id,
                           start_date, end_date, daily_rate_snapshot, total_amount, status
                    FROM bookings
                    WHERE booking_id = %s AND renter_id = %s
                    FOR UPDATE
                    """,
                    (booking_id, session["user_id"]),
                )
                booking = cursor.fetchone()
                if not booking or booking["status"] != "active":
                    raise ValueError("Only your active rentals can be returned.")
                cursor.execute(
                    "SELECT fn_late_return_charge(%s, %s, NOW()) AS late_charge",
                    (booking["daily_rate_snapshot"], booking["end_date"]),
                )
                late_charge = cursor.fetchone()["late_charge"]
                notes = request.form.get("notes", "").strip()[:2000] or None
                write_cursor = connection.cursor()
                try:
                    write_cursor.execute("SET @rentmate_actor_id = %s", (session["user_id"],))
                    write_cursor.execute(
                        """
                        INSERT INTO returns
                            (booking_id, returned_at, condition_status, late_charges, notes)
                        VALUES (%s, NOW(), %s, %s, %s)
                        """,
                        (booking_id, condition, late_charge, notes),
                    )
                    write_cursor.execute(
                        "UPDATE bookings SET status = 'completed' WHERE booking_id = %s",
                        (booking_id,),
                    )
                    write_cursor.execute(
                        """
                        INSERT INTO rental_history
                            (booking_id, renter_id, owner_id, equipment_id,
                             rental_start, rental_end, final_amount, completed_at)
                        VALUES (%s, %s, %s, %s, %s, DATE(NOW()), %s, NOW())
                        """,
                        (
                            booking_id, booking["renter_id"], booking["owner_id"],
                            booking["equipment_id"], booking["start_date"],
                            booking["total_amount"] + late_charge,
                        ),
                    )
                finally:
                    write_cursor.close()
                connection.commit()
            except Exception:
                connection.rollback()
                raise
            finally:
                cursor.close()
    except ValueError as error:
        flash(str(error), "danger")
    except MySQLError as error:
        flash(error.msg or "Return could not be recorded.", "danger")
    else:
        flash(f"Return confirmed. Late fee: ₹{late_charge:.2f}. You can now submit a review.", "success")
    return redirect(url_for("renter.bookings"))


@booking_bp.post("/bookings/<int:booking_id>/review")
@roles_required("renter")
def review(booking_id: int):
    try:
        rating = int(request.form.get("rating", "0"))
    except ValueError:
        rating = 0
    comment = request.form.get("comment", "").strip()[:2000]
    if not 1 <= rating <= 5:
        flash("Choose a rating from 1 to 5.", "danger")
        return redirect(url_for("renter.bookings"))

    booking = fetch_one(
        """
        SELECT equipment_id FROM bookings
        WHERE booking_id = %s AND renter_id = %s AND status = 'completed'
        """,
        (booking_id, session["user_id"]),
    )
    if not booking:
        flash("Only your completed bookings can be reviewed.", "danger")
        return redirect(url_for("renter.bookings"))

    try:
        execute(
            """
            INSERT INTO reviews (booking_id, renter_id, equipment_id, rating, comment)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (booking_id, session["user_id"], booking["equipment_id"], rating, comment or None),
        )
    except MySQLError as error:
        flash(error.msg or "Review could not be saved.", "danger")
    else:
        flash("Review submitted.", "success")
    return redirect(url_for("renter.bookings"))


@booking_bp.post("/complaints")
@login_required
def create_complaint():
    subject = request.form.get("subject", "").strip()[:200]
    description = request.form.get("description", "").strip()[:65000]
    booking_value = request.form.get("booking_id", "").strip()
    if booking_value and not booking_value.isdigit():
        flash("Choose a valid related booking.", "danger")
        return redirect(url_for("renter.complaints"))
    booking_id = int(booking_value) if booking_value else None
    if not subject or not description:
        flash("Enter a subject and complaint description.", "danger")
        return redirect(url_for("renter.complaints"))

    if booking_id:
        owns_booking = fetch_one(
            """
            SELECT booking_id FROM bookings
            WHERE booking_id = %s AND (renter_id = %s OR owner_id = %s)
            """,
            (booking_id, session["user_id"], session["user_id"]),
        )
        if not owns_booking and session.get("role") != "admin":
            flash("You can only complain about your own booking.", "danger")
            return redirect(url_for("renter.complaints"))

    execute(
        """
        INSERT INTO complaints (booking_id, reporter_id, subject, description)
        VALUES (%s, %s, %s, %s)
        """,
        (booking_id, session["user_id"], subject, description),
    )
    flash("Complaint submitted.", "success")
    return redirect(url_for("renter.complaints"))
