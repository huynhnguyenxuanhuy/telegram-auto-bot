import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-5.4-mini").strip()

BOT_NAME = os.getenv("BOT_NAME", "Telegram Auto Bot").strip()
BOT_OWNER = os.getenv("BOT_OWNER", "Huy").strip()
ENABLE_AI = os.getenv("ENABLE_AI", "true").lower() == "true"

ADMIN_APP_HOST = os.getenv("ADMIN_APP_HOST", "127.0.0.1").strip()
ADMIN_APP_PORT = int(os.getenv("ADMIN_APP_PORT", "5001").strip())
SECRET_KEY = os.getenv("SECRET_KEY", "super-secret-key").strip()

DATABASE_PATH = os.getenv("DATABASE_PATH", "data/bot.db").strip()