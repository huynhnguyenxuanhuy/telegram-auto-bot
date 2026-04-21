from typing import Optional

from werkzeug.security import check_password_hash

from database.db import fetch_one, execute_and_commit


def authenticate_admin(username: str, password: str):
    admin = fetch_one("""
        SELECT id, username, full_name, email, password_hash, role, is_active
        FROM admins
        WHERE username = ?
        LIMIT 1
    """, (username.strip(),))

    if not admin:
        return None

    if admin["is_active"] != 1:
        return None

    if not check_password_hash(admin["password_hash"], password):
        return None

    execute_and_commit("""
        UPDATE admins
        SET last_login = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (admin["id"],))

    return admin


def get_admin_by_id(admin_id: int):
    return fetch_one("""
        SELECT id, username, full_name, email, role, is_active, created_at, updated_at, last_login
        FROM admins
        WHERE id = ?
        LIMIT 1
    """, (admin_id,))


def is_logged_in(session) -> bool:
    return bool(session.get("admin_id"))


def has_role(session, allowed_roles) -> bool:
    admin_role = session.get("admin_role")
    return admin_role in allowed_roles