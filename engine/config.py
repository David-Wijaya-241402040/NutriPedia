ACTIVITY_MULTIPLIERS = {
    "sedentary":    {"factor": 1.2,  "label_id": "Tidak aktif (kerja duduk)",        "label_en": "Sedentary (desk job)"},
    "light":        {"factor": 1.375,"label_id": "Aktif ringan (olahraga 1-3x/minggu)","label_en": "Lightly active (1-3x/week)"},
    "moderate":     {"factor": 1.55, "label_id": "Aktif sedang (olahraga 3-5x/minggu)","label_en": "Moderately active (3-5x/week)"},
    "active":       {"factor": 1.725,"label_id": "Sangat aktif (6-7x/minggu)",        "label_en": "Very active (6-7x/week)"},
    "extra_active": {"factor": 1.9,  "label_id": "Ekstra aktif (atlet/kerja keras)",  "label_en": "Extra active (athlete)"},
}

MEAL_DISTRIBUTION = {
    "breakfast": 0.25,
    "lunch":     0.35,
    "dinner":    0.30,
    "snack":     0.10,
}

NUTRITION_GOAL_WEIGHTS = {
    "high_protein": {
        "protein_score":  0.40,
        "fiber_score":    0.15,
        "carb_score":     0.10,
        "price_score":    0.20,
        "calorie_match":  0.15,
    },
    "high_fiber": {
        "protein_score":  0.15,
        "fiber_score":    0.40,
        "carb_score":     0.15,
        "price_score":    0.15,
        "calorie_match":  0.15,
    },
    "high_carb": {
        "protein_score":  0.10,
        "fiber_score":    0.10,
        "carb_score":     0.45,
        "price_score":    0.20,
        "calorie_match":  0.15,
    },
    "balanced": {
        "protein_score":  0.25,
        "fiber_score":    0.20,
        "carb_score":     0.20,
        "price_score":    0.20,
        "calorie_match":  0.15,
    },
}

# Normalization reference values (realistic maximums per meal)
MAUT_NORMS = {
    "protein_max": 60.0,  # g
    "fiber_max":   20.0,  # g
    "carb_max":   120.0,  # g
    "price_min":  2000,   # IDR cheapest
    "price_max":  80000,  # IDR most expensive
}