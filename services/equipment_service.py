from pathlib import Path
from typing import Any
from uuid import uuid4

from werkzeug.utils import secure_filename

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def save_equipment_image(upload: Any, upload_folder: Path) -> str | None:
    if not upload or not upload.filename:
        return None

    safe_name = secure_filename(upload.filename)
    extension = Path(safe_name).suffix.lower()
    if extension not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValueError("Upload a JPG, PNG, or WebP image.")

    upload_folder.mkdir(parents=True, exist_ok=True)
    stored_name = f"{uuid4().hex}{extension}"
    upload.save(upload_folder / stored_name)
    return f"/static/uploads/{stored_name}"
