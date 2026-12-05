from functools import wraps
from typing import Any, Callable, TypeVar, cast

from flask import abort, session

from db import fetch_one

F = TypeVar("F", bound=Callable[..., Any])


def _session_user_is_active(role: str | None = None) -> bool:
    user_id = session.get("user_id")
    if not user_id:
        return False
    if role:
        account = fetch_one(
            """
            SELECT u.user_id
            FROM users u
            JOIN user_role_assignments ura ON ura.user_id = u.user_id
            JOIN user_roles r ON r.role_id = ura.role_id
            WHERE u.user_id = %s AND u.status = 'active' AND r.role_name = %s
            """,
            (user_id, role),
        )
    else:
        account = fetch_one(
            "SELECT user_id FROM users WHERE user_id = %s AND status = 'active'",
            (user_id,),
        )
    return account is not None


def login_required(view: F) -> F:
    @wraps(view)
    def wrapped(*args: Any, **kwargs: Any) -> Any:
        if not _session_user_is_active():
            session.clear()
            abort(401)
        return view(*args, **kwargs)

    return cast(F, wrapped)


def roles_required(*roles: str) -> Callable[[F], F]:
    def decorator(view: F) -> F:
        @wraps(view)
        def wrapped(*args: Any, **kwargs: Any) -> Any:
            if not session.get("user_id"):
                abort(401)
            if session.get("role") not in roles:
                abort(403)
            if not any(_session_user_is_active(role) for role in roles):
                session.clear()
                abort(401)
            return view(*args, **kwargs)

        return cast(F, wrapped)

    return decorator
