from typing import Optional

from database.db import fetch_all, fetch_one, execute_and_commit


def normalize_text(text: str) -> str:
    return text.strip().lower()


def get_keyword_reply(text: str) -> Optional[str]:
    normalized = normalize_text(text)
    rows = fetch_all(
        "SELECT keyword, reply FROM keywords WHERE is_active = 1 ORDER BY id DESC"
    )

    for row in rows:
        keyword = normalize_text(row["keyword"])
        if keyword and keyword in normalized:
            return row["reply"]

    return None


def get_keyword_stats() -> dict:
    total_row = fetch_one("SELECT COUNT(*) AS total FROM keywords")
    active_row = fetch_one("SELECT COUNT(*) AS total FROM keywords WHERE is_active = 1")
    inactive_row = fetch_one("SELECT COUNT(*) AS total FROM keywords WHERE is_active = 0")

    return {
        "total": total_row["total"] if total_row else 0,
        "active": active_row["total"] if active_row else 0,
        "inactive": inactive_row["total"] if inactive_row else 0,
    }


def get_keyword_by_id(keyword_id: int):
    return fetch_one(
        """
        SELECT id, keyword, reply, is_active, created_at, updated_at
        FROM keywords
        WHERE id = ?
        """,
        (keyword_id,)
    )


def search_keywords(search: str = "", status: str = "", page: int = 1, per_page: int = 10) -> dict:
    where_parts = ["1 = 1"]
    params = []

    if search.strip():
        where_parts.append("(LOWER(keyword) LIKE ? OR LOWER(reply) LIKE ?)")
        keyword_search = f"%{search.strip().lower()}%"
        params.extend([keyword_search, keyword_search])

    if status == "active":
        where_parts.append("is_active = 1")
    elif status == "inactive":
        where_parts.append("is_active = 0")

    where_clause = " AND ".join(where_parts)

    count_query = f"SELECT COUNT(*) AS total FROM keywords WHERE {where_clause}"
    total_row = fetch_one(count_query, params)
    total = total_row["total"] if total_row else 0

    offset = (page - 1) * per_page

    data_query = f"""
        SELECT id, keyword, reply, is_active, created_at, updated_at
        FROM keywords
        WHERE {where_clause}
        ORDER BY id DESC
        LIMIT ? OFFSET ?
    """
    rows = fetch_all(data_query, [*params, per_page, offset])

    total_pages = max((total + per_page - 1) // per_page, 1)

    return {
        "items": rows,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages,
    }


def add_keyword(keyword: str, reply: str, is_active: int = 1) -> None:
    execute_and_commit(
        """
        INSERT INTO keywords (keyword, reply, is_active, updated_at)
        VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        """,
        (keyword.strip(), reply.strip(), is_active)
    )


def update_keyword(keyword_id: int, keyword: str, reply: str, is_active: int) -> None:
    execute_and_commit(
        """
        UPDATE keywords
        SET keyword = ?, reply = ?, is_active = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (keyword.strip(), reply.strip(), is_active, keyword_id)
    )


def toggle_keyword_status(keyword_id: int) -> None:
    execute_and_commit(
        """
        UPDATE keywords
        SET is_active = CASE WHEN is_active = 1 THEN 0 ELSE 1 END,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (keyword_id,)
    )


def delete_keyword(keyword_id: int) -> None:
    execute_and_commit(
        "DELETE FROM keywords WHERE id = ?",
        (keyword_id,)
    )