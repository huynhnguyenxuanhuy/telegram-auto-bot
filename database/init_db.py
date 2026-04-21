from database.db import execute_and_commit, fetch_one
from werkzeug.security import generate_password_hash


def create_tables() -> None:
    execute_and_commit("""
    CREATE TABLE IF NOT EXISTS keywords (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        keyword TEXT NOT NULL UNIQUE,
        reply TEXT NOT NULL,
        is_active INTEGER NOT NULL DEFAULT 1,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    execute_and_commit("""
    CREATE TABLE IF NOT EXISTS chat_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id TEXT,
        username TEXT,
        message TEXT NOT NULL,
        bot_reply TEXT NOT NULL,
        source TEXT NOT NULL,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    execute_and_commit("""
    CREATE TABLE IF NOT EXISTS shop_settings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        shop_name TEXT NOT NULL DEFAULT 'Telegram Auto Bot',
        hotline TEXT DEFAULT '',
        zalo TEXT DEFAULT '',
        address TEXT DEFAULT '',
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    execute_and_commit("""
    CREATE TABLE IF NOT EXISTS admins (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        full_name TEXT NOT NULL,
        email TEXT DEFAULT '',
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'staff',
        is_active INTEGER NOT NULL DEFAULT 1,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        last_login DATETIME
    )
    """)


def seed_default_keywords() -> None:
    default_data = [
        ("xin chào", "Chào bạn nha 👋 Shop mình đang online, bạn cần tư vấn gì cứ nhắn mình nhé."),
        ("giá", "Bạn nhắn rõ tên sản phẩm hoặc gửi mẫu để mình báo giá nhanh cho bạn nhé."),
        ("ship", "Shop có hỗ trợ giao hàng. Bạn gửi giúp mình địa chỉ/khu vực để mình tư vấn phí ship nhé."),
        ("thanh toán", "Shop hỗ trợ chuyển khoản và các hình thức thanh toán phù hợp tuỳ đơn hàng."),
        ("zalo", "Bạn cần hỗ trợ nhanh thì để lại số Zalo hoặc yêu cầu thông tin liên hệ nhé."),
    ]

    for keyword, reply in default_data:
        existing = fetch_one("SELECT id FROM keywords WHERE keyword = ?", (keyword,))
        if not existing:
            execute_and_commit(
                "INSERT INTO keywords (keyword, reply, is_active) VALUES (?, ?, 1)",
                (keyword, reply)
            )


def seed_default_settings() -> None:
    existing = fetch_one("SELECT id FROM shop_settings LIMIT 1")
    if not existing:
        execute_and_commit("""
        INSERT INTO shop_settings (shop_name, hotline, zalo, address)
        VALUES (?, ?, ?, ?)
        """, ("Telegram Auto Bot", "", "", ""))


def seed_default_admin() -> None:
    existing = fetch_one("SELECT id FROM admins LIMIT 1")
    if not existing:
        execute_and_commit("""
        INSERT INTO admins (username, full_name, email, password_hash, role, is_active, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (
            "admin",
            "Super Admin",
            "",
            generate_password_hash("admin123", method="pbkdf2:sha256"),
            "super_admin",
            1
        ))


def init_database() -> None:
    create_tables()
    seed_default_keywords()
    seed_default_settings()
    seed_default_admin()


if __name__ == "__main__":
    init_database()
    print("Database initialized successfully.")