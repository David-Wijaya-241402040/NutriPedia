import json
import os
import streamlit as st
from database.allergens import ALLERGEN_DISPLAY, ALLERGEN_OPTIONS

@st.cache_data
def load_db(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)

BASE_DIR = "database"

CARBOHYDRATES = load_db(os.path.join(BASE_DIR, "carbohydrates.json"))
PROTEINS = load_db(os.path.join(BASE_DIR, "proteins.json"))
VEGETABLES = load_db(os.path.join(BASE_DIR, "vegetables.json"))
FRUITS = load_db(os.path.join(BASE_DIR, "fruits.json"))

ALL_FOODS = {**CARBOHYDRATES, **PROTEINS, **VEGETABLES, **FRUITS}

def get_food_by_category(category: str) -> dict:
    """Return all foods of a given category."""
    return {k: v for k, v in ALL_FOODS.items() if v["category"] == category}


def get_carb_options() -> dict:
    """Return all carbohydrate options for user selection."""
    return CARBOHYDRATES


def filter_by_allergens(foods: dict, user_allergens: list) -> dict:
    """Remove foods that contain any of the user's allergens."""
    if not user_allergens:
        return foods
    return {
        k: v
        for k, v in foods.items()
        if not any(a in v.get("allergens", []) for a in user_allergens)
    }


def calculate_food_nutrition(food_key: str, serving_gram: float = None) -> dict:
    """Calculate nutrition for a specific serving size."""
    food = ALL_FOODS.get(food_key)
    if not food:
        return {}
    serving = serving_gram or food["serving_gram"]
    factor = serving / 100.0
    return {
        "calories": round(food["calories_per_100g"] * factor, 1),
        "protein": round(food["protein_per_100g"] * factor, 1),
        "carbs": round(food["carbs_per_100g"] * factor, 1),
        "fat": round(food["fat_per_100g"] * factor, 1),
        "fiber": round(food["fiber_per_100g"] * factor, 1),
        "price": food["price_idr"],
    }
