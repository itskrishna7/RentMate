import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("FLASK_SECRET_KEY")
    MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
    MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
    MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "rentmate")
    MYSQL_USER = os.getenv("MYSQL_USER", "rentmate_app")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024
    UPLOAD_FOLDER = Path(__file__).resolve().parent / "static" / "uploads"
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("FLASK_HTTPS", "0") == "1"
    PERMANENT_SESSION_LIFETIME = 60 * 60 * 8
    DEBUG = os.getenv("FLASK_DEBUG", "0") == "1"
