from engine.knowledge_base import ALL_FOODS
from engine.utils import _clamp

class KBRDynamicPenalty:
    """
    Domain knowledge rules that adjust scores dynamically.
    Also tracks picked menus and applies a 5-round decay penalty.
    """

    # Knowledge rules: (condition_fn, score_multiplier, reason)
    RULES = [
        # R1: High-protein goal → reward animal proteins
        ("high_protein", lambda foods: any(
            ALL_FOODS.get(k, {}).get("calories_per_100g", 0) > 150 and
            ALL_FOODS.get(k, {}).get("protein_per_100g", 0) > 20
            for k in foods
        ), 1.15, "high_animal_protein"),

        # R2: High-fiber goal → reward veg + legume combos
        ("high_fiber", lambda foods: any(
            ALL_FOODS.get(k, {}).get("fiber_per_100g", 0) > 3 for k in foods
        ), 1.12, "high_fiber_item"),

        # R3: Balanced goal → reward having both veg AND fruit
        ("balanced", lambda foods: (
            any(ALL_FOODS.get(k, {}).get("category") == "vegetable" for k in foods) and
            any(ALL_FOODS.get(k, {}).get("category") == "fruit" for k in foods)
        ), 1.10, "veg_and_fruit_present"),

        # R4: Budget reward — under 70% of budget
        ("any", lambda foods: sum(ALL_FOODS.get(k, {}).get("price_idr", 0) for k in foods), 1.08, "budget_efficient"),

        # R5: Indonesian food preference bonus
        ("any_origin", lambda foods: sum(
            1 for k in foods if ALL_FOODS.get(k, {}).get("origin") == "indonesia"
        ), 1.05, "local_food_bonus"),
    ]

    def __init__(self):
        # picked_menus: {frozenset(keys): rounds_remaining}
        self.picked_menus: dict = {}

    def tick_round(self):
        """Decrement penalty counters each round."""
        expired = [k for k, v in self.picked_menus.items() if v <= 0]
        for k in expired:
            del self.picked_menus[k]
        for k in self.picked_menus:
            self.picked_menus[k] -= 1

    def mark_picked(self, combo_keys: list):
        """User picked this menu — penalise for 5 rounds."""
        self.picked_menus[frozenset(combo_keys)] = 5

    def is_penalised(self, combo_keys: list) -> bool:
        return frozenset(combo_keys) in self.picked_menus

    def apply_rules(self, combo_keys: list, base_score: float,
                    nutrition_goal: str, budget: int) -> tuple[float, list]:
        """Apply domain rules and return adjusted score + triggered rules."""
        score = base_score
        triggered = []

        # R2: High-fiber item
        if nutrition_goal == "high_fiber":
            if any(ALL_FOODS.get(k, {}).get("fiber_per_100g", 0) > 3 for k in combo_keys):
                score *= 1.12
                triggered.append("🌿 High-fiber ingredients detected")

        # R1: High-protein animal protein
        if nutrition_goal == "high_protein":
            if any(
                ALL_FOODS.get(k, {}).get("protein_per_100g", 0) > 20
                for k in combo_keys
            ):
                score *= 1.15
                triggered.append("💪 High-protein source detected")

        # R3: Balanced — veg + fruit both present
        if nutrition_goal == "balanced":
            has_veg   = any(ALL_FOODS.get(k, {}).get("category") == "vegetable" for k in combo_keys)
            has_fruit = any(ALL_FOODS.get(k, {}).get("category") == "fruit"     for k in combo_keys)
            if has_veg and has_fruit:
                score *= 1.10
                triggered.append("🥗 Great balance: veggies + fruit")

        # R4: Budget efficiency
        total_price = sum(ALL_FOODS.get(k, {}).get("price_idr", 0) for k in combo_keys)
        if total_price < budget * 0.70:
            score *= 1.08
            triggered.append("💰 Budget-efficient choice")

        # R5: Local food bonus
        local_count = sum(1 for k in combo_keys if ALL_FOODS.get(k, {}).get("origin") == "indonesia")
        if local_count >= 2:
            score *= 1.05
            triggered.append("🇮🇩 Locally inspired menu")

        # Dynamic penalty: picked menu suppressed
        if self.is_penalised(combo_keys):
            score *= 0.0  # fully suppressed
            triggered.append("⛔ Recently picked — suppressed")

        return _clamp(score, 0, 1), triggered