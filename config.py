import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen3:1.7b"

NEWS_URL = "https://hnrss.org/frontpage"

TASKS_FILE = BASE_DIR / "tasks.json"
BRIEFINGS_DIR = BASE_DIR / "briefings"

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
