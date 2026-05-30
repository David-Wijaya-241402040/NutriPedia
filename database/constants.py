import os

RANK_EMOJI  = {1:"🥇", 2:"🥈", 3:"🥉"}
CAT_LABELS  = {"carbohydrate":"Karbo","protein":"Protein","vegetable":"Sayur","fruit":"Buah"}
HISTORY_FILE = os.path.join(os.path.dirname(__file__), "pick_history.txt")

MEAL_TYPES = {
    "breakfast": {"label_id":"🌅 Sarapan",        "label_en":"Breakfast", "pct":0.25},
    "lunch":     {"label_id":"☀️ Makan Siang",    "label_en":"Lunch",     "pct":0.35},
    "dinner":    {"label_id":"🌙 Makan Malam",    "label_en":"Dinner",    "pct":0.30},
    "snack":     {"label_id":"🍎 Snack / Cemilan","label_en":"Snack",     "pct":0.10},
}