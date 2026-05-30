from engine.knowledge_base import ALL_FOODS
from engine.utils import _clamp

def hso_scale_meal(combo_keys: list, target_calories: float) -> dict:
    """
    Heuristically scale the carbohydrate serving to hit target_calories.
    The carb (index 0) is the variable serving; proteins/veg/fruit are fixed.

    Returns dict: {key: scaled_gram, ...}
    """
    if not combo_keys:
        return {}

    carb_key = combo_keys[0]
    other_keys = combo_keys[1:]

    # Fixed nutrition from proteins, veg, fruit
    fixed_cal = sum(
        ALL_FOODS[k]["calories_per_100g"] * ALL_FOODS[k]["serving_gram"] / 100
        for k in other_keys if k in ALL_FOODS
    )

    remaining_cal = target_calories - fixed_cal

    carb_food = ALL_FOODS.get(carb_key, {})
    carb_cal_per_g = carb_food.get("calories_per_100g", 130) / 100.0

    if carb_cal_per_g > 0:
        optimal_carb_gram = remaining_cal / carb_cal_per_g
        # Clamp: 50–350 g is realistic
        optimal_carb_gram = _clamp(optimal_carb_gram, 50, 350)
    else:
        optimal_carb_gram = carb_food.get("serving_gram", 200)

    scaled = {carb_key: round(optimal_carb_gram)}
    for k in other_keys:
        if k in ALL_FOODS:
            scaled[k] = ALL_FOODS[k]["serving_gram"]

    return scaled


def compute_scaled_nutrition(scaled_servings: dict) -> dict:
    """Aggregate nutrition for a combo with scaled servings."""
    totals = {"calories": 0, "protein": 0, "carbs": 0, "fat": 0, "fiber": 0, "price": 0}
    for key, gram in scaled_servings.items():
        food = ALL_FOODS.get(key)
        if not food:
            continue
        f = gram / 100.0
        totals["calories"] += food["calories_per_100g"] * f
        totals["protein"]  += food["protein_per_100g"] * f
        totals["carbs"]    += food["carbs_per_100g"]   * f
        totals["fat"]      += food["fat_per_100g"]     * f
        totals["fiber"]    += food["fiber_per_100g"]   * f
        totals["price"]    += food["price_idr"]
    return {k: round(v, 1) for k, v in totals.items()}
