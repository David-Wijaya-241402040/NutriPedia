from engine.utils import _clamp
from engine.config import NUTRITION_GOAL_WEIGHTS, MAUT_NORMS

def maut_score(meal_nutrition: dict, budget: int, nutrition_goal: str) -> float:
    """
    Compute MAUT score [0,1] for a meal given its aggregate nutrition.
    meal_nutrition: {protein, fiber, carbs, calories, price}
    """
    weights = NUTRITION_GOAL_WEIGHTS.get(nutrition_goal, NUTRITION_GOAL_WEIGHTS["balanced"])
    n = MAUT_NORMS

    protein_u = _clamp(meal_nutrition["protein"] / n["protein_max"], 0, 1)
    fiber_u   = _clamp(meal_nutrition["fiber"]   / n["fiber_max"],   0, 1)
    carb_u    = _clamp(meal_nutrition["carbs"]   / n["carb_max"],    0, 1)

    # Price utility: cheaper = better (inverted)
    price = meal_nutrition.get("price", budget)
    price_u = 1 - _clamp((price - n["price_min"]) / (n["price_max"] - n["price_min"]), 0, 1)

    cal_match_u = 0.0  # populated after HSO scaling

    raw = (
        weights["protein_score"]  * protein_u +
        weights["fiber_score"]    * fiber_u    +
        weights["carb_score"]     * carb_u     +
        weights["price_score"]    * price_u
    )
    # Normalise to [0,1] excluding calorie_match (added post-HSO)
    total_w = 1.0 - weights["calorie_match"]
    return raw / total_w if total_w > 0 else raw


def maut_add_calorie_match(base_score: float, cal_actual: float, cal_target: float,
                            nutrition_goal: str) -> float:
    """Add calorie match utility after HSO scaling."""
    weights = NUTRITION_GOAL_WEIGHTS.get(nutrition_goal, NUTRITION_GOAL_WEIGHTS["balanced"])
    cal_match = 1 - _clamp(abs(cal_actual - cal_target) / cal_target, 0, 1)
    return _clamp(base_score * (1 - weights["calorie_match"]) +
                  weights["calorie_match"] * cal_match, 0, 1)
