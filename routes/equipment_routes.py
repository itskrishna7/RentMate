from decimal import Decimal, InvalidOperation

from flask import Blueprint, abort, render_template, request

from db import fetch_all, fetch_one

equipment_bp = Blueprint("equipment", __name__)


@equipment_bp.get("/equipment")
def listing():
    search = request.args.get("q", "").strip()[:100]
    category_value = request.args.get("category", "").strip()
    minimum_value = request.args.get("min_price", "").strip()
    maximum_value = request.args.get("max_price", "").strip()

    conditions = ["1 = 1"]
    params: list[object] = []

    if search:
        conditions.append("(title LIKE %s OR brand LIKE %s OR description LIKE %s)")
        pattern = f"%{search}%"
        params.extend([pattern, pattern, pattern])
    if category_value.isdigit():
        conditions.append("category_id = %s")
        params.append(int(category_value))
    for field, raw_value, operator in (
        ("daily_rate", minimum_value, ">="),
        ("daily_rate", maximum_value, "<="),
    ):
        if raw_value:
            try:
                amount = Decimal(raw_value)
                if amount < 0:
                    raise InvalidOperation
            except InvalidOperation:
                abort(400, description="Price filters must be non-negative numbers.")
            conditions.append(f"{field} {operator} %s")
            params.append(amount)

    items = fetch_all(
        f"""
        SELECT e.equipment_id, e.title, e.brand, e.daily_rate, e.location,
               e.condition_status, c.category_name, u.full_name AS owner_name,
               (SELECT i.image_path FROM equipment_images i
                WHERE i.equipment_id = e.equipment_id AND i.is_primary = TRUE
                ORDER BY i.image_id LIMIT 1) AS primary_image
        FROM available_equipment_view e
        JOIN categories c ON c.category_name = e.category_name
        JOIN users u ON u.user_id = e.owner_id
        WHERE {' AND '.join(conditions)}
        ORDER BY e.created_at DESC, e.equipment_id DESC
        LIMIT 100
        """,
        tuple(params),
    )
    categories = fetch_all("SELECT category_id, category_name FROM categories ORDER BY category_name")
    return render_template("equipment_list.html", items=items, categories=categories)


@equipment_bp.get("/equipment/<int:equipment_id>")
def detail(equipment_id: int):
    item = fetch_one(
        """
        SELECT e.*, c.category_name, u.full_name AS owner_name
        FROM equipment e
        JOIN categories c ON c.category_id = e.category_id
        JOIN users u ON u.user_id = e.owner_id
        WHERE e.equipment_id = %s
        """,
        (equipment_id,),
    )
    if not item:
        abort(404)
    images = fetch_all(
        "SELECT image_path, is_primary FROM equipment_images WHERE equipment_id = %s ORDER BY is_primary DESC, image_id",
        (equipment_id,),
    )
    reviews = fetch_all(
        """
        SELECT r.rating, r.comment, r.created_at, u.full_name
        FROM reviews r JOIN users u ON u.user_id = r.renter_id
        WHERE r.equipment_id = %s ORDER BY r.created_at DESC
        """,
        (equipment_id,),
    )
    return render_template("equipment_detail.html", item=item, images=images, reviews=reviews)
