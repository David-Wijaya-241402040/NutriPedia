def score_label(score: float) -> str:
    if score >= 0.85: return "⭐ Excellent"
    if score >= 0.70: return "✅ Very Good"
    if score >= 0.55: return "👍 Good"
    return "🔵 Decent"

def nutrition_goal_label(goal: str) -> tuple[str, str]:
    labels = {
        "high_protein": ("🥩 Tinggi Protein", "High Protein"),
        "high_fiber":   ("🌾 Tinggi Serat",   "High Fiber"),
        "high_carb":    ("🍚 Tinggi Karbo",   "High Carb"),
        "balanced":     ("⚖️ Seimbang",       "Balanced"),
    }
    return labels.get(goal, ("⚖️ Seimbang", "Balanced"))