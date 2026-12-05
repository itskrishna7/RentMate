from flask import Blueprint, render_template, session

from auth import roles_required
from db import fetch_all, fetch_one

renter_bp = Blueprint("renter", __name__)


@renter_bp.get("/renter")
@roles_required("renter")
def dashboard():
    user_id = session["user_id"]
    counts = fetch_one(
        """
        SELECT COUNT(*) AS total_bookings,
               SUM(status IN ('paid', 'active')) AS active_rentals,
               SUM(status = 'completed') AS completed_rentals,
               SUM(status = 'pending') AS pending_bookings
        FROM bookings WHERE renter_id = %s
        """,
        (user_id,),
    )
    payments = fetch_all(
        """
        SELECT p.payment_id, p.amount, p.payment_status, p.paid_at,
               e.title AS equipment_title
        FROM payments p
        JOIN bookings b ON b.booking_id = p.booking_id
        JOIN equipment e ON e.equipment_id = b.equipment_id
        WHERE b.renter_id = %s
        ORDER BY p.payment_id DESC LIMIT 10
        """,
        (user_id,),
    )
    return render_template("renter_dashboard.html", counts=counts, payments=payments)


@renter_bp.get("/my/bookings")
@roles_required("renter")
def bookings():
    items = fetch_all(
        """
        SELECT b.*, e.title AS equipment_title,
               EXISTS (SELECT 1 FROM reviews r WHERE r.booking_id = b.booking_id) AS reviewed,
               EXISTS (SELECT 1 FROM payments p
                       WHERE p.booking_id = b.booking_id AND p.payment_status = 'completed') AS paid
        FROM bookings b JOIN equipment e ON e.equipment_id = b.equipment_id
        WHERE b.renter_id = %s
        ORDER BY b.created_at DESC
        """,
        (session["user_id"],),
    )
    return render_template("bookings.html", bookings=items)


@renter_bp.get("/complaints")
@roles_required("renter", "owner", "admin")
def complaints():
    items = fetch_all(
        """
        SELECT c.*, reporter.full_name AS reporter_name
        FROM complaints c JOIN users reporter ON reporter.user_id = c.reporter_id
        WHERE c.reporter_id = %s
        ORDER BY c.created_at DESC
        """,
        (session["user_id"],),
    )
    own_bookings = fetch_all(
        """
        SELECT booking_id, start_date, end_date
        FROM bookings
        WHERE renter_id = %s OR owner_id = %s
        ORDER BY booking_id DESC LIMIT 100
        """,
        (session["user_id"], session["user_id"]),
    )
    return render_template("complaints.html", complaints=items, bookings=own_bookings)
