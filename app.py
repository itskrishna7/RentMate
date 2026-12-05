import logging
import os

from flask import Flask, render_template
from flask_wtf.csrf import CSRFProtect
from mysql.connector import Error as MySQLError

from config import Config

csrf = CSRFProtect()


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    secret_key = app.config["SECRET_KEY"]
    if not secret_key or len(secret_key) < 32 or secret_key.startswith("replace-"):
        raise RuntimeError("Set FLASK_SECRET_KEY to a random value of at least 32 characters in .env.")

    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    csrf.init_app(app)

    from routes.admin_routes import admin_bp
    from routes.auth_routes import auth_bp
    from routes.booking_routes import booking_bp
    from routes.equipment_routes import equipment_bp
    from routes.owner_routes import owner_bp
    from routes.renter_routes import renter_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(equipment_bp)
    app.register_blueprint(booking_bp)
    app.register_blueprint(renter_bp)
    app.register_blueprint(owner_bp)
    app.register_blueprint(admin_bp)

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.errorhandler(401)
    def unauthorized(_error):
        return render_template("error.html", code=401, message="Please sign in to continue."), 401

    @app.errorhandler(403)
    def forbidden(_error):
        return render_template("error.html", code=403, message="You do not have permission to access this page."), 403

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("error.html", code=404, message="The requested page was not found."), 404

    @app.errorhandler(MySQLError)
    def database_error(error: MySQLError):
        app.logger.error("Database request failed: %s", error, exc_info=True)
        return render_template(
            "error.html",
            code=503,
            message="The database request failed. Check the MySQL service and application configuration.",
        ), 503

    logging.basicConfig(level=logging.INFO)
    return app


if __name__ == "__main__":
    application = create_app()
    application.run(debug=application.config["DEBUG"])
