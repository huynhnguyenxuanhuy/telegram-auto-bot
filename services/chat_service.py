from typing import Optional
import csv
from io import StringIO

from services.keyword_service import get_keyword_reply
from services.ai_service import ask_ai
from database.db import execute_and_commit, fetch_all, fetch_one
from config import ENABLE_AI


async def generate_bot_reply(message_text: str, user_id: int, username: Optional[str]):
    keyword_reply = get_keyword_reply(message_text)

    if keyword_reply:
        return keyword_reply, "keyword"

    if ENABLE_AI:
        ai_reply = await ask_ai(
            user_message=message_text,
            user_id=user_id,
            username=username
        )
        return ai_reply, "ai"

    fallback_reply = "Mình đã nhận tin nhắn. Bạn nhắn rõ hơn giúp mình để shop hỗ trợ nhé."
    return fallback_reply, "fallback"


def save_chat_log(
    user_id: Optional[str],
    username: Optional[str],
    message: str,
    bot_reply: str,
    source: str
) -> None:
    execute_and_commit(
        """
        INSERT INTO chat_logs (user_id, username, message, bot_reply, source)
        VALUES (?, ?, ?, ?, ?)
        """,
        (user_id, username, message, bot_reply, source)
    )


def get_chat_log_stats() -> dict:
    total_row = fetch_one("SELECT COUNT(*) AS total FROM chat_logs")
    keyword_row = fetch_one("SELECT COUNT(*) AS total FROM chat_logs WHERE source = 'keyword'")
    ai_row = fetch_one("SELECT COUNT(*) AS total FROM chat_logs WHERE source = 'ai'")
    fallback_row = fetch_one("SELECT COUNT(*) AS total FROM chat_logs WHERE source = 'fallback'")

    return {
        "total": total_row["total"] if total_row else 0,
        "keyword": keyword_row["total"] if keyword_row else 0,
        "ai": ai_row["total"] if ai_row else 0,
        "fallback": fallback_row["total"] if fallback_row else 0,
    }


def search_chat_logs(search: str = "", source: str = "", page: int = 1, per_page: int = 10) -> dict:
    where_parts = ["1 = 1"]
    params = []

    if search.strip():
        where_parts.append("(LOWER(username) LIKE ? OR LOWER(message) LIKE ? OR LOWER(bot_reply) LIKE ?)")
        s = f"%{search.strip().lower()}%"
        params.extend([s, s, s])

    if source in ("keyword", "ai", "fallback"):
        where_parts.append("source = ?")
        params.append(source)

    where_clause = " AND ".join(where_parts)

    count_query = f"SELECT COUNT(*) AS total FROM chat_logs WHERE {where_clause}"
    total_row = fetch_one(count_query, params)
    total = total_row["total"] if total_row else 0

    offset = (page - 1) * per_page

    data_query = f"""
        SELECT id, user_id, username, message, bot_reply, source, created_at
        FROM chat_logs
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


def export_chat_logs_csv() -> str:
    rows = fetch_all("""
        SELECT id, user_id, username, message, bot_reply, source, created_at
        FROM chat_logs
        ORDER BY id DESC
    """)

    output = StringIO()
    writer = csv.writer(output)

    writer.writerow(["ID", "User ID", "Username", "Message", "Bot Reply", "Source", "Created At"])

    for row in rows:
        writer.writerow([
            row["id"],
            row["user_id"],
            row["username"],
            row["message"],
            row["bot_reply"],
            row["source"],
            row["created_at"],
        ])

    return output.getvalue()