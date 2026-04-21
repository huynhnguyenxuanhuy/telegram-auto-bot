from database.db import fetch_one, execute_and_commit


def get_shop_settings():
    return fetch_one("""
        SELECT id, shop_name, hotline, zalo, address, updated_at
        FROM shop_settings
        LIMIT 1
    """)


def update_shop_settings(shop_name: str, hotline: str, zalo: str, address: str) -> None:
    execute_and_commit("""
        UPDATE shop_settings
        SET shop_name = ?, hotline = ?, zalo = ?, address = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = (SELECT id FROM shop_settings LIMIT 1)
    """, (shop_name.strip(), hotline.strip(), zalo.strip(), address.strip()))