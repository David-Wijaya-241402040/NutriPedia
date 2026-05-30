from typing import Optional
from engine.knowledge_base import ALL_FOODS

class CSPValidator:
    """
    Checks hard constraints that a meal combo must satisfy.
    A combo is (carb_key, protein_keys, veg_key_or_None, fruit_key_or_None).
    """

    def __init__(
        self,
        user_allergens: list,
        budget_idr: int,
        target_calories: float,
        calorie_tolerance: float = 0.20,  # ±20% of target
        required_carb: Optional[str] = None,
    ):
        self.allergens = user_allergens
        self.budget = budget_idr
        self.target_cal = target_calories
        self.cal_min = target_calories * (1 - calorie_tolerance)
        self.cal_max = target_calories * (1 + calorie_tolerance)
        self.required_carb = required_carb

    def passes(self, combo: dict) -> tuple[bool, str]:
        """Returns (passed, reason_if_failed)."""

        # C1: Required carb
        if self.required_carb and combo["carb"] != self.required_carb:
            return False, "carb_mismatch"

        # C2: Allergens — already filtered at candidate level, but double-check
        all_keys = [combo["carb"]] + combo["proteins"]
        if combo.get("vegetable"):
            all_keys.append(combo["vegetable"])
        if combo.get("fruit"):
            all_keys.append(combo["fruit"])
        for key in all_keys:
            food = ALL_FOODS.get(key, {})
            for a in food.get("allergens", []):
                if a in self.allergens:
                    return False, f"allergen:{a}"

        # C3: Budget
        total_price = sum(ALL_FOODS[k]["price_idr"] for k in all_keys if k in ALL_FOODS)
        if total_price > self.budget:
            return False, "over_budget"

        # C4: Calorie window (pre-scaling estimate)
        total_cal = sum(
            (ALL_FOODS[k]["calories_per_100g"] * ALL_FOODS[k]["serving_gram"] / 100)
            for k in all_keys if k in ALL_FOODS
        )
        # Allow wider window pre-scaling; HSO will fix it later
        if total_cal > self.target_cal * 2.5:
            return False, "way_over_calories"

        return True, "ok"