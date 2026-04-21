from telegram import Update
from telegram.ext import ContextTypes

from config import BOT_NAME, ENABLE_AI


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (
        f"🤖 {BOT_NAME}\n\n"
        "Chào bạn, mình là trợ lý tự động của shop.\n"
        "Bạn cứ nhắn sản phẩm / giá / ship / thanh toán để mình hỗ trợ.\n\n"
        "Lệnh hiện có:\n"
        "/start - khởi động bot\n"
        "/help - hướng dẫn\n"
        "/ping - kiểm tra bot\n"
        "/mode - xem chế độ trả lời"
    )
    await update.message.reply_text(text)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (
        "Cách dùng bot:\n"
        "- Nhắn nội dung bạn cần tư vấn\n"
        "- Nếu trúng keyword bot sẽ trả lời ngay\n"
        "- Nếu không trúng keyword và AI đang bật thì bot sẽ dùng AI hỗ trợ\n"
        "- Dùng /ping để test bot"
    )
    await update.message.reply_text(text)


async def ping_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("pong ✅ Bot đang chạy ổn.")


async def mode_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    ai_status = "ON" if ENABLE_AI else "OFF"
    await update.message.reply_text(
        f"Current mode:\n- Keyword reply: ON\n- AI reply: {ai_status}"
    )