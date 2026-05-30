import os, datetime
from database.constants import HISTORY_FILE

def save_pick_to_file(history_entry: dict):
    """Append a pick to the text history file in the required format."""
    now = datetime.datetime.now()
    date_str = now.strftime("%d-%m-%Y")
    time_str = now.strftime("%H:%M") + " WIB"

    menu_names = "\n".join(f"  - {n}" for n in history_entry["menu"])
    budget_val = history_entry["price"]

    block = (
        f"Tanggal : {date_str}\n"
        f"Waktu   : {time_str}\n"
        f"Menu    :\n{menu_names}\n"
        f"Budget  :\n  Rp{budget_val:,}\n"
        f"{'─' * 40}\n"
    )
    with open(HISTORY_FILE, "a", encoding="utf-8") as f:
        f.write(block)


def load_history_file() -> str:
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return f.read()
    return ""