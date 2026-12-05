from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from auth import roles_required
from db import fetch_all, fetch_one, get_connection

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.get("")
@roles_required("admin")
def dashboard():
    metrics = fetch_one(
        """
        SELECT
          (SELECT COUNT(*) FROM users) AS total_users,
          (SELECT COUNT(*) FROM equipment) AS total_equipment,
          (SELECT COUNT(*) FROM bookings) AS total_bookings,
          (SELECT COALESCE(SUM(amount), 0) FROM payments WHERE payment_status = 'completed') AS total_revenue,
          (SELECT COUNT(*) FROM complaints WHERE status IN ('open', 'investigating')) AS pending_complaints
        """
    )
    popular_categories = fetch_all(
        """
        SELECT c.category_name, COUNT(b.booking_id) AS booking_count
        FROM categories c
        LEFT JOIN equipment e ON e.category_id = c.category_id
        LEFT JOIN bookings b ON b.equipment_id = e.equipment_id
        GROUP BY c.category_id, c.category_name
        ORDER BY booking_count DESC, c.category_name
        """
    )
    monthly = fetch_all(
        """
        SELECT DATE_FORMAT(created_at, '%Y-%m') AS month, COUNT(*) AS booking_count
        FROM bookings
        WHERE created_at >= DATE_SUB(CURDATE(), INTERVAL 12 MONTH)
        GROUP BY DATE_FORMAT(created_at, '%Y-%m')
        ORDER BY month
        """
    )
    complaints = fetch_all(
        """
        SELECT c.complaint_id, c.subject, c.status, c.created_at, u.full_name AS reporter
        FROM complaints c JOIN users u ON u.user_id = c.reporter_id
        WHERE c.status IN ('open', 'investigating')
        ORDER BY c.created_at LIMIT 20
        """
    )
    users = fetch_all(
        """
        SELECT u.user_id, u.full_name, u.email, u.status,
               GROUP_CONCAT(r.role_name ORDER BY r.role_name SEPARATOR ', ') AS roles
        FROM users u
        LEFT JOIN user_role_assignments ura ON ura.user_id = u.user_id
        LEFT JOIN user_roles r ON r.role_id = ura.role_id
        GROUP BY u.user_id, u.full_name, u.email, u.status
        ORDER BY u.created_at DESC LIMIT 50
        """
    )
    return render_template(
        "admin_dashboard.html",
        metrics=metrics,
        categories=popular_categories,
        monthly=monthly,
        complaints=complaints,
        users=users,
    )


@admin_bp.post("/complaints/<int:complaint_id>/status")
@roles_required("admin")
def complaint_status(complaint_id: int):
    status = request.form.get("status")
    resolution = request.form.get("resolution", "").strip()[:4000] or None
    if status not in {"investigating", "resolved", "closed"}:
        flash("Choose a valid complaint status.", "danger")
        return redirect(url_for("admin.dashboard"))

    with get_connection() as connection:
        cursor = connection.cursor()
        try:
            cursor.execute(
                "UPDATE complaints SET status = %s, resolution = %s WHERE complaint_id = %s",
                (status, resolution, complaint_id),
            )
            connection.commit()
            changed = cursor.rowcount
        finally:
            cursor.close()
    flash("Complaint updated." if changed else "Complaint not found.",
          "success" if changed else "warning")
    return redirect(url_for("admin.dashboard"))


@admin_bp.post("/categories")
@roles_required("admin")
def create_category():
    from mysql.connector import IntegrityError

    name = request.form.get("category_name", "").strip()
    description = request.form.get("description", "").strip() or None
    if not name or len(name) > 100:
        flash("Category name must contain 1–100 characters.", "danger")
        return redirect(url_for("admin.dashboard"))
    try:
        with get_connection() as connection:
            cursor = connection.cursor()
            try:
                cursor.execute(
                    "INSERT INTO categories (category_name, description) VALUES (%s, %s)",
                    (name, description),
                )
                connection.commit()
            finally:
                cursor.close()
    except IntegrityError:
        flash("That category already exists.", "warning")
    else:
        flash("Category added.", "success")
    return redirect(url_for("admin.dashboard"))


@admin_bp.post("/users/<int:user_id>/status")
@roles_required("admin")
def update_user_status(user_id: int):
    status = request.form.get("status")
    if status not in {"active", "suspended"} or user_id == session["user_id"]:
        flash("Choose a valid user status; you cannot suspend your own account.", "danger")
        return redirect(url_for("admin.dashboard"))
    with get_connection() as connection:
        cursor = connection.cursor()
        try:
            cursor.execute("UPDATE users SET status = %s WHERE user_id = %s", (status, user_id))
            connection.commit()
            changed = cursor.rowcount
        finally:
            cursor.close()
    flash("User updated." if changed else "User not found.",
          "success" if changed else "warning")
    return redirect(url_for("admin.dashboard"))


@admin_bp.get("/reports")
@roles_required("admin")
def reports():
    equipment = fetch_all("SELECT * FROM equipment_rental_report_view ORDER BY booking_count DESC")
    owners = fetch_all("SELECT * FROM owner_rental_summary_view ORDER BY rental_earnings DESC")
    return render_template("reports.html", equipment=equipment, owners=owners)
