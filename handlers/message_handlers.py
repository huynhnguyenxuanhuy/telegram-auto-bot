import logging
import time
from collections import defaultdict

from telegram import Update
from telegram.ext import ContextTypes

from services.chat_service import generate_bot_reply, save_chat_log

logger = logging.getLogger(__name__)

USER_LAST_MESSAGE_TIME = defaultdict(float)
MIN_SECONDS_BETWEEN_MESSAGES = 1.2


async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.message
    if not message or not message.text:
        return

    user = update.effective_user
    chat_id = update.effective_chat.id
    text = message.text.strip()

    now = time.time()
    last_time = USER_LAST_MESSAGE_TIME[user.id]
    if now - last_time < MIN_SECONDS_BETWEEN_MESSAGES:
        return
    USER_LAST_MESSAGE_TIME[user.id] = now

    logger.info("User %s (%s) in chat %s: %s", user.full_name, user.id, chat_id, text)

    reply_text, source = await generate_bot_reply(
        message_text=text,
        user_id=user.id,
        username=user.username
    )

    save_chat_log(
        user_id=str(user.id),
        username=user.username or user.full_name,
        message=text,
        bot_reply=reply_text,
        source=source
    )

    await message.reply_text(reply_text[:4000])


async def handle_non_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text("Hiện tại shop đang xử lý tin nhắn text trước nhé.")