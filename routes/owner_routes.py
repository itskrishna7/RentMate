from decimal import Decimal, InvalidOperation

from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for
from mysql.connector import Error as MySQLError

from auth import roles_required
from db import fetch_all, fetch_one, get_connection
from services.equipment_service import save_equipment_image

owner_bp = Blueprint("owner", __name__, url_prefix="/owner")


def _form_amount(field: str, *, allow_zero: bool = False) -> Decimal:
    value = Decimal(request.form.get(field, ""))
    if not value.is_finite() or value < 0 or (not allow_zero and value == 0):
        raise InvalidOperation
    return value


@owner_bp.get("")
@roles_required("owner")
def dashboard():
    owner_id = session["user_id"]
    summary = fetch_one(
        "SELECT * FROM owner_rental_summary_view WHERE owner_id = %s",
        (owner_id,),
    )
    requests = fetch_all(
        """
        SELECT b.booking_id, b.start_date, b.end_date, b.total_amount,
               renter.full_name AS renter_name, e.title AS equipment_title
        FROM bookings b
        JOIN users renter ON renter.user_id = b.renter_id
        JOIN equipment e ON e.equipment_id = b.equipment_id
        WHERE b.owner_id = %s AND b.status = 'pending'
        ORDER BY b.created_at
        """,
        (owner_id,),
    )
    items = fetch_all(
        "SELECT equipment_id, title, availability_status, daily_rate FROM equipment WHERE owner_id = %s",
        (owner_id,),
    )
    history = fetch_all(
        """
        SELECT b.booking_id, b.status, b.start_date, b.end_date, b.total_amount,
               renter.full_name AS renter_name, e.title AS equipment_title
        FROM bookings b
        JOIN users renter ON renter.user_id = b.renter_id
        JOIN equipment e ON e.equipment_id = b.equipment_id
        WHERE b.owner_id = %s
        ORDER BY b.created_at DESC LIMIT 20
        """,
        (owner_id,),
    )
    return render_template(
        "owner_dashboard.html", summary=summary, requests=requests,
        equipment=items, history=history,
    )


@owner_bp.route("/equipment", methods=["GET", "POST"])
@roles_required("owner")
def equipment():
    if request.method == "POST":
        try:
            title = request.form.get("title", "").strip()
            category_id = int(request.form.get("category_id", "0"))
            daily_rate = _form_amount("daily_rate")
            deposit = _form_amount("security_deposit", allow_zero=True)
            if not title or len(title) > 150:
                raise ValueError("Provide an equipment title of 1–150 characters.")
            image_path = save_equipment_image(request.files.get("image"), current_app.config["UPLOAD_FOLDER"])
            with get_connection() as connection:
                cursor = connection.cursor()
                try:
                    connection.start_transaction()
                    cursor.execute(
                        """
                        INSERT INTO equipment
                            (owner_id, category_id, title, brand, model, description,
                             daily_rate, security_deposit, location)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """,
                        (
                            session["user_id"], category_id, title,
                            request.form.get("brand", "").strip()[:100] or None,
                            request.form.get("model", "").strip()[:100] or None,
                            request.form.get("description", "").strip() or None,
                            daily_rate, deposit,
                            request.form.get("location", "").strip()[:255] or None,
                        ),
                    )
                    equipment_id = cursor.lastrowid
                    if image_path:
                        cursor.execute(
                            "INSERT INTO equipment_images (equipment_id, image_path, is_primary) VALUES (%s, %s, TRUE)",
                            (equipment_id, image_path),
                        )
                    connection.commit()
                except Exception:
                    connection.rollback()
                    raise
                finally:
                    cursor.close()
        except (ValueError, InvalidOperation):
            flash("Enter a title, valid category, positive daily rate, and non-negative deposit.", "danger")
            return redirect(url_for("owner.equipment"))
        except MySQLError as error:
            flash(error.msg or "Listing could not be saved.", "danger")
            return redirect(url_for("owner.equipment"))
        flash("Equipment listing added.", "success")
        return redirect(url_for("owner.equipment"))

    items = fetch_all(
        "SELECT * FROM equipment WHERE owner_id = %s ORDER BY created_at DESC",
        (session["user_id"],),
    )
    categories = fetch_all("SELECT category_id, category_name FROM categories ORDER BY category_name")
    return render_template("owner_equipment.html", equipment=items, categories=categories)


@owner_bp.post("/equipment/<int:equipment_id>/update")
@roles_required("owner")
def update_equipment(equipment_id: int):
    try:
        title = request.form.get("title", "").strip()
        category_id = int(request.form.get("category_id", "0"))
        daily_rate = _form_amount("daily_rate")
        deposit = _form_amount("security_deposit", allow_zero=True)
        if not title or len(title) > 150:
            raise ValueError("Enter a valid listing title.")
        with get_connection() as connection:
            cursor = connection.cursor()
            try:
                cursor.execute(
                    """
                    UPDATE equipment
                    SET category_id = %s, title = %s, brand = %s, model = %s,
                        description = %s, daily_rate = %s, security_deposit = %s,
                        location = %s
                    WHERE equipment_id = %s AND owner_id = %s
                    """,
                    (
                        category_id, title,
                        request.form.get("brand", "").strip()[:100] or None,
                        request.form.get("model", "").strip()[:100] or None,
                        request.form.get("description", "").strip() or None,
                        daily_rate, deposit,
                        request.form.get("location", "").strip()[:255] or None,
                        equipment_id, session["user_id"],
                    ),
                )
                connection.commit()
                changed = cursor.rowcount
            finally:
                cursor.close()
    except (ValueError, InvalidOperation):
        flash("Check the title, category, daily rate, and deposit values.", "danger")
    except MySQLError as error:
        flash(error.msg or "Listing could not be updated.", "danger")
    else:
        flash("Listing updated." if changed else "Listing not found or unchanged.",
              "success" if changed else "warning")
    return redirect(url_for("owner.equipment"))


@owner_bp.post("/equipment/<int:equipment_id>/delete")
@roles_required("owner")
def delete_equipment(equipment_id: int):
    try:
        with get_connection() as connection:
            cursor = connection.cursor()
            try:
                cursor.execute(
                    "DELETE FROM equipment WHERE equipment_id = %s AND owner_id = %s",
                    (equipment_id, session["user_id"]),
                )
                connection.commit()
                deleted = cursor.rowcount
            finally:
                cursor.close()
    except MySQLError as error:
        flash(error.msg or "Listing could not be removed.", "danger")
    else:
        flash("Listing removed." if deleted else "Listing not found.", "success" if deleted else "warning")
    return redirect(url_for("owner.equipment"))


@owner_bp.post("/bookings/<int:booking_id>/decision")
@roles_required("owner")
def booking_decision(booking_id: int):
    decision = request.form.get("decision")
    if decision not in {"approved", "rejected"}:
        flash("Invalid booking decision.", "danger")
        return redirect(url_for("owner.dashboard"))

    try:
        with get_connection() as connection:
            cursor = connection.cursor()
            try:
                cursor.execute("SET @rentmate_actor_id = %s", (session["user_id"],))
                cursor.execute(
                    """
                    UPDATE bookings SET status = %s
                    WHERE booking_id = %s AND owner_id = %s AND status = 'pending'
                    """,
                    (decision, booking_id, session["user_id"]),
                )
                connection.commit()
                changed = cursor.rowcount
            finally:
                cursor.close()
    except MySQLError as error:
        flash(error.msg or "Booking decision could not be saved.", "danger")
    else:
        flash("Booking request updated." if changed else "Pending booking not found.",
              "success" if changed else "warning")
    return redirect(url_for("owner.dashboard"))

@owner_bp.post("/equipment/<int:equipment_id>/maintenance")
@roles_required("owner")
def schedule_maintenance(equipment_id: int):
    from datetime import date

    maintenance_type = request.form.get("maintenance_type", "").strip()[:100]
    start_text = request.form.get("start_date", "")
    end_text = request.form.get("end_date", "")
    try:
        start_date = date.fromisoformat(start_text)
        end_date = date.fromisoformat(end_text) if end_text else None
        cost = _form_amount("cost", allow_zero=True)
        if not maintenance_type or (end_date and end_date < start_date):
            raise ValueError("Enter a valid maintenance type and date range.")
        with get_connection() as connection:
            cursor = connection.cursor()
            try:
                cursor.execute(
                    """
                    INSERT INTO equipment_maintenance
                        (equipment_id, maintenance_type, start_date, end_date, cost, notes)
                    SELECT e.equipment_id, %s, %s, %s, %s, %s
                    FROM equipment e
                    WHERE e.equipment_id = %s AND e.owner_id = %s
                    """,
                    (
                        maintenance_type, start_date, end_date, cost,
                        request.form.get("notes", "").strip() or None,
                        equipment_id, session["user_id"],
                    ),
                )
                connection.commit()
                created = cursor.rowcount
            finally:
                cursor.close()
    except (ValueError, InvalidOperation):
        flash("Enter valid maintenance details.", "danger")
    except MySQLError as error:
        flash(error.msg or "Maintenance could not be scheduled.", "danger")
    else:
        flash("Maintenance scheduled." if created else "Equipment listing not found.",
              "success" if created else "warning")
    return redirect(url_for("owner.equipment"))
