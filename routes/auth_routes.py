import re

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from mysql.connector import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from db import get_connection, fetch_one

auth_bp = Blueprint("auth", __name__)
EMAIL_PATTERN = re.compile(r"^[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}$", re.IGNORECASE)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")

    full_name = request.form.get("full_name", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    role_name = request.form.get("role", "")

    if not full_name or len(full_name) > 100 or len(email) > 255 or not EMAIL_PATTERN.fullmatch(email):
        flash("Enter a name and a valid email address.", "danger")
        return render_template("register.html"), 400
    if len(password) < 10 or len(password) > 256:
        flash("Password must contain 10–256 characters.", "danger")
        return render_template("register.html"), 400
    if role_name not in {"renter", "owner"}:
        flash("Choose renter or owner as your account role.", "danger")
        return render_template("register.html"), 400

    try:
        with get_connection() as connection:
            cursor = connection.cursor()
            try:
                connection.start_transaction()
                cursor.execute(
                    "INSERT INTO users (full_name, email, password_hash) VALUES (%s, %s, %s)",
                    (full_name, email, generate_password_hash(password)),
                )
                user_id = cursor.lastrowid
                cursor.execute("SELECT role_id FROM user_roles WHERE role_name = %s", (role_name,))
                role = cursor.fetchone()
                if role is None:
                    raise RuntimeError(f"The {role_name} role is missing; load the database seed data.")
                cursor.execute(
                    "INSERT INTO user_role_assignments (user_id, role_id) VALUES (%s, %s)",
                    (user_id, role[0]),
                )
                connection.commit()
            except Exception:
                connection.rollback()
                raise
            finally:
                cursor.close()
    except IntegrityError:
        flash("An account with that email already exists.", "danger")
        return render_template("register.html"), 409

    flash("Account created. You can now sign in.", "success")
    return redirect(url_for("auth.login"))


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    user = fetch_one(
        """
        SELECT u.user_id, u.full_name, u.password_hash,
               (SELECT r.role_name
                FROM user_role_assignments ura
                JOIN user_roles r ON r.role_id = ura.role_id
                WHERE ura.user_id = u.user_id
                ORDER BY FIELD(r.role_name, 'admin', 'owner', 'renter')
                LIMIT 1) AS role_name
        FROM users u
        WHERE u.email = %s AND u.status = 'active'
        """,
        (email,),
    )
    if not user or not user["role_name"] or not check_password_hash(user["password_hash"], password):
        flash("Email or password is incorrect.", "danger")
        return render_template("login.html"), 401

    session.clear()
    session.permanent = True
    session["user_id"] = user["user_id"]
    session["full_name"] = user["full_name"]
    session["role"] = user["role_name"]

    destination = {
        "renter": "renter.dashboard",
        "owner": "owner.dashboard",
        "admin": "admin.dashboard",
    }[user["role_name"]]
    return redirect(url_for(destination))


@auth_bp.post("/logout")
def logout():
    session.clear()
    flash("You have been signed out.", "info")
    return redirect(url_for("index"))
