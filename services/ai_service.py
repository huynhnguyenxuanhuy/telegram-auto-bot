import aiohttp
from typing import Optional

from config import OPENAI_API_KEY, OPENAI_MODEL, BOT_NAME, BOT_OWNER

SYSTEM_PROMPT = f"""
You are {BOT_NAME}, a smart Telegram sales assistant owned by {BOT_OWNER}.

Rules:
- Reply naturally in the same language as the customer
- Be concise, helpful, and sales-oriented
- If the customer asks about product, price, shipping, payment, or order flow, guide them clearly
- Never invent store policies or prices if not provided
- If information is missing, ask one short follow-up question
- Keep replies suitable for Telegram chat
""".strip()


async def ask_ai(user_message: str, user_id: int, username: Optional[str] = None) -> str:
    if not OPENAI_API_KEY:
        return "Shop chưa cấu hình AI, bạn vui lòng nhắn rõ nhu cầu để shop hỗ trợ thủ công nhé."

    url = "https://api.openai.com/v1/responses"
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": OPENAI_MODEL,
        "input": [
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": f"User ID: {user_id}\nUsername: {username or 'unknown'}\nMessage: {user_message}",
            }
        ]
    }

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(url, headers=headers, json=payload, timeout=60) as response:
                if response.status != 200:
                    error_text = await response.text()
                    return f"AI error ({response.status}): {error_text[:300]}"

                data = await response.json()

        if data.get("output_text"):
            return data["output_text"].strip()

        output = data.get("output", [])
        texts = []

        for item in output:
            contents = item.get("content", [])
            for block in contents:
                if block.get("type") == "output_text":
                    texts.append(block.get("text", ""))

        final_text = "\n".join(text for text in texts if text).strip()
        return final_text or "Mình chưa tạo được câu trả lời phù hợp."

    except Exception as error:
        return f"Có lỗi khi gọi AI: {str(error)}"