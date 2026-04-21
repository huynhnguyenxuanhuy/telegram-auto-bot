from werkzeug.security import generate_password_hash

from database.db import fetch_all, fetch_one, execute_and_commit


def get_all_admins():
    return fetch_all("""
        SELECT id, username, full_name, email, role, is_active, created_at, updated_at, last_login
        FROM admins
        ORDER BY id DESC
    """)


def get_admin_stats() -> dict:
    total_row = fetch_one("SELECT COUNT(*) AS total FROM admins")
    active_row = fetch_one("SELECT COUNT(*) AS total FROM admins WHERE is_active = 1")
    super_admin_row = fetch_one("SELECT COUNT(*) AS total FROM admins WHERE role = 'super_admin'")
    manager_row = fetch_one("SELECT COUNT(*) AS total FROM admins WHERE role = 'manager'")
    staff_row = fetch_one("SELECT COUNT(*) AS total FROM admins WHERE role = 'staff'")

    return {
        "total": total_row["total"] if total_row else 0,
        "active": active_row["total"] if active_row else 0,
        "super_admin": super_admin_row["total"] if super_admin_row else 0,
        "manager": manager_row["total"] if manager_row else 0,
        "staff": staff_row["total"] if staff_row else 0,
    }


def get_admin_by_id(admin_id: int):
    return fetch_one("""
        SELECT id, username, full_name, email, role, is_active, created_at, updated_at, last_login
        FROM admins
        WHERE id = ?
        LIMIT 1
    """, (admin_id,))


def get_admin_with_password_hash(admin_id: int):
    return fetch_one("""
        SELECT id, username, full_name, email, password_hash, role, is_active
        FROM admins
        WHERE id = ?
        LIMIT 1
    """, (admin_id,))


def create_admin(username: str, full_name: str, email: str, password: str, role: str, is_active: int) -> None:
    execute_and_commit("""
        INSERT INTO admins (username, full_name, email, password_hash, role, is_active, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
    """, (
        username.strip(),
        full_name.strip(),
        email.strip(),
        generate_password_hash(password, method="pbkdf2:sha256"),
        role.strip(),
        is_active
    ))


def update_admin(admin_id: int, username: str, full_name: str, email: str, role: str, is_active: int) -> None:
    execute_and_commit("""
        UPDATE admins
        SET username = ?, full_name = ?, email = ?, role = ?, is_active = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (
        username.strip(),
        full_name.strip(),
        email.strip(),
        role.strip(),
        is_active,
        admin_id
    ))


def update_admin_password(admin_id: int, new_password: str) -> None:
    execute_and_commit("""
        UPDATE admins
        SET password_hash = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (
        generate_password_hash(new_password, method="pbkdf2:sha256"),
        admin_id
    ))


def delete_admin(admin_id: int) -> None:
    execute_and_commit("DELETE FROM admins WHERE id = ?", (admin_id,))