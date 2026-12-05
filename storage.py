
from datetime import date

from config import BRIEFINGS_DIR


def save_briefing(message):
    BRIEFINGS_DIR.mkdir(mode=0o700, exist_ok=True)

    file_path = BRIEFINGS_DIR / f"{date.today().isoformat()}.txt"

    file_path.write_text(message, encoding="utf-8")

    return file_path

