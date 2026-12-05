import os
import re
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import MagicMock, patch

os.environ.setdefault("FLASK_SECRET_KEY", "unit-test-secret-key-long-random-value")

from app import create_app


class RentMateAppTests(unittest.TestCase):
    def setUp(self) -> None:
        self.app = create_app()
        self.app.config.update(TESTING=True, WTF_CSRF_ENABLED=True)
        self.client = self.app.test_client()

    def test_public_pages_render(self) -> None:
        for path in ("/", "/login", "/register"):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)

    def test_role_pages_require_login(self) -> None:
        for path in ("/renter", "/owner", "/admin"):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 401)

    def test_role_guard_rejects_wrong_role(self) -> None:
        with self.client.session_transaction() as browser_session:
            browser_session["user_id"] = 10
            browser_session["role"] = "renter"

        self.assertEqual(self.client.get("/admin").status_code, 403)

    def test_post_requires_csrf_token(self) -> None:
        self.assertEqual(self.client.post("/logout").status_code, 400)

    def test_registration_rejects_invalid_email_before_database_access(self) -> None:
        self.app.config["WTF_CSRF_ENABLED"] = False
        response = self.client.post(
            "/register",
            data={
                "full_name": "Test User",
                "email": "not-an-email",
                "password": "long-enough-password",
                "role": "renter",
            },
        )
        self.assertEqual(response.status_code, 400)

    def test_price_filter_rejects_non_numeric_input(self) -> None:
        self.assertEqual(self.client.get("/equipment?min_price=free").status_code, 400)

    def test_equipment_list_uses_category_fallback_for_missing_and_broken_images(self) -> None:
        items = [
            {
                "equipment_id": 1,
                "title": "Portable Projector",
                "brand": "Epson",
                "daily_rate": Decimal("650.00"),
                "location": "Mumbai",
                "category_name": "Projectors",
                "primary_image": "/static/images/equipment/missing-projector.jpg",
            },
            {
                "equipment_id": 2,
                "title": "Tablet",
                "brand": "Apple",
                "daily_rate": Decimal("400.00"),
                "location": "Pune",
                "category_name": "Laptops and Tablets",
                "primary_image": None,
            },
        ]
        categories = [
            {"category_id": 1, "category_name": "Projectors"},
            {"category_id": 2, "category_name": "Laptops and Tablets"},
        ]

        with patch("routes.equipment_routes.fetch_all", side_effect=[items, categories]):
            response = self.client.get("/equipment")

        self.assertEqual(response.status_code, 200)
        html = response.get_data(as_text=True)
        self.assertIn('data-fallback-src="/static/images/equipment/projector.svg"', html)
        self.assertIn('src="/static/images/equipment/tablet.svg"', html)
        self.assertIn('onerror="this.onerror=null;this.src=this.dataset.fallbackSrc"', html)
        self.assertTrue(
            (Path(self.app.root_path) / "static" / "images" / "equipment" / "projector.svg").is_file()
        )

    def test_return_history_insert_uses_matching_sql_parameters(self) -> None:
        self.app.config["WTF_CSRF_ENABLED"] = False
        booking = {
            "booking_id": 25,
            "equipment_id": 3,
            "renter_id": 10,
            "owner_id": 11,
            "start_date": "2026-12-05",
            "end_date": "2026-12-07",
            "daily_rate_snapshot": Decimal("500.00"),
            "total_amount": Decimal("4000.00"),
            "status": "active",
        }
        read_cursor = MagicMock()
        read_cursor.fetchone.side_effect = [
            booking,
            {"late_charge": Decimal("0.00")},
        ]
        write_cursor = MagicMock()
        connection = MagicMock()
        connection.cursor.side_effect = [read_cursor, write_cursor]

        with self.client.session_transaction() as browser_session:
            browser_session["user_id"] = 10
            browser_session["role"] = "renter"

        with (
            patch("auth.fetch_one", return_value={"user_id": 10}),
            patch("routes.booking_routes.get_connection") as get_connection,
        ):
            get_connection.return_value.__enter__.return_value = connection
            response = self.client.post(
                "/bookings/25/return",
                data={"condition_status": "good"},
            )

        self.assertEqual(response.status_code, 302)
        history_insert = next(
            call for call in write_cursor.execute.call_args_list
            if "INSERT INTO rental_history" in call.args[0]
        )
        query, parameters = history_insert.args
        self.assertEqual(query.count("%s"), len(parameters))

    def test_templates_compile(self) -> None:
        template_dir = Path(self.app.root_path) / self.app.template_folder
        template_names = [path.name for path in template_dir.glob("*.html")]
        for template_name in template_names:
            with self.subTest(template=template_name):
                self.app.jinja_env.get_template(template_name)

    def test_template_endpoints_exist(self) -> None:
        template_dir = Path(self.app.root_path) / self.app.template_folder
        endpoints = {rule.endpoint for rule in self.app.url_map.iter_rules()}
        for path in template_dir.glob("*.html"):
            for endpoint in re.findall(r"url_for\(['\"]([^'\"]+)", path.read_text(encoding="utf-8")):
                with self.subTest(template=path.name, endpoint=endpoint):
                    self.assertIn(endpoint, endpoints)


if __name__ == "__main__":
    unittest.main()
