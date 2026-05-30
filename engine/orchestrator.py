import random
import math
from typing import Optional
from engine.knowledge_base import (
    CARBOHYDRATES, PROTEINS, VEGETABLES, FRUITS, ALL_FOODS,
    filter_by_allergens, calculate_food_nutrition,
)

from engine.algorithm.csp_filter import CSPValidator
from engine.algorithm.maut_scoring import maut_score, maut_add_calorie_match
from engine.algorithm.hso_optimizer import hso_scale_meal, compute_scaled_nutrition
from engine.algorithm.kbr_penalty import KBRDynamicPenalty
from engine.algorithm.diversity import select_diverse_top3

class NutriPediaEngine:
    """
    Main recommendation engine.
    Call .generate_menus() to get TOP-3 menu recommendations.
    """

    def __init__(self, kbr: KBRDynamicPenalty = None):
        self.kbr = kbr or KBRDynamicPenalty()

    def generate_menus(
        self,
        target_calories: float,
        nutrition_goal: str,
        budget_idr: int,
        user_allergens: list,
        preferred_carb: Optional[str] = None,
        include_vegetable: bool = True,
        include_fruit: bool = True,
        n_candidates: int = 400,
    ) -> list:
        """
        Generate TOP-3 menus using CSP → HSO → MAUT → KBR-DP → Diversity.

        Returns list of dicts with full menu detail + scores.
        """

        # --- Filter foods by allergens ---
        safe_carbs    = filter_by_allergens(CARBOHYDRATES, user_allergens)
        safe_proteins = filter_by_allergens(PROTEINS,      user_allergens)
        safe_vegs     = filter_by_allergens(VEGETABLES,    user_allergens)
        safe_fruits   = filter_by_allergens(FRUITS,        user_allergens)

        if preferred_carb and preferred_carb in safe_carbs:
            carb_pool = {preferred_carb: safe_carbs[preferred_carb]}
        elif preferred_carb and preferred_carb not in safe_carbs:
            # preferred carb conflicts with allergen → use all
            carb_pool = safe_carbs
        else:
            carb_pool = safe_carbs

        carb_keys    = list(carb_pool.keys())
        protein_keys = list(safe_proteins.keys())
        veg_keys     = list(safe_vegs.keys())
        fruit_keys   = list(safe_fruits.keys())

        if not carb_keys or not protein_keys:
            return []  # impossible to form a meal

        # --- CSP Validator ---
        csp = CSPValidator(
            user_allergens=user_allergens,
            budget_idr=budget_idr,
            target_calories=target_calories,
            required_carb=preferred_carb if preferred_carb in safe_carbs else None,
        )

        # --- Generate & Score Candidates ---
        scored_combos = []
        seen = set()

        attempts = 0
        max_attempts = n_candidates * 8

        while len(scored_combos) < n_candidates and attempts < max_attempts:
            attempts += 1

            # Random combo assembly
            carb   = random.choice(carb_keys) if not preferred_carb or preferred_carb not in safe_carbs else preferred_carb
            # 1-2 proteins
            n_prot = random.choices([1, 2], weights=[0.6, 0.4])[0]
            proteins = random.sample(protein_keys, min(n_prot, len(protein_keys)))
            veg   = random.choice(veg_keys)   if include_vegetable and veg_keys   else None
            fruit = random.choice(fruit_keys) if include_fruit     and fruit_keys else None

            # Deduplicate
            key_sig = (carb, tuple(sorted(proteins)), veg, fruit)
            if key_sig in seen:
                continue
            seen.add(key_sig)

            combo = {"carb": carb, "proteins": proteins, "vegetable": veg, "fruit": fruit}
            passed, reason = csp.passes(combo)
            if not passed:
                continue

            # All keys
            all_keys = [carb] + proteins
            if veg:   all_keys.append(veg)
            if fruit: all_keys.append(fruit)

            # HSO: scale carb serving
            scaled = hso_scale_meal(all_keys, target_calories)
            nutrition = compute_scaled_nutrition(scaled)

            # MAUT base score
            base = maut_score(nutrition, budget_idr, nutrition_goal)
            # MAUT + calorie match
            final_maut = maut_add_calorie_match(base, nutrition["calories"], target_calories, nutrition_goal)

            # KBR-DP
            adj_score, rules_triggered = self.kbr.apply_rules(all_keys, final_maut, nutrition_goal, budget_idr)

            if adj_score <= 0:
                continue  # suppressed

            scored_combos.append({
                "combo":           combo,
                "combo_keys":      all_keys,
                "scaled_servings": scaled,
                "nutrition":       nutrition,
                "score":           adj_score,
                "maut_score":      final_maut,
                "rules_triggered": rules_triggered,
            })

        # --- Sort by score ---
        scored_combos.sort(key=lambda x: x["score"], reverse=True)

        # --- Diversity selection ---
        top3 = select_diverse_top3(scored_combos)

        # --- Enrich with display info ---
        return [self._enrich(m, rank + 1) for rank, m in enumerate(top3)]

    def _enrich(self, menu: dict, rank: int) -> dict:
        """Add human-readable display info to a menu result."""
        items = []
        for key, gram in menu["scaled_servings"].items():
            food = ALL_FOODS.get(key, {})
            n = compute_scaled_nutrition({key: gram})
            items.append({
                "key":      key,
                "name_id":  food.get("name_id", key),
                "name_en":  food.get("name_en", key),
                "category": food.get("category", ""),
                "gram":     gram,
                "nutrition": n,
                "price_idr": food.get("price_idr", 0),
                "allergens": food.get("allergens", []),
                "origin":    food.get("origin", ""),
            })

        menu["rank"]  = rank
        menu["items"] = items
        menu["total_price"] = sum(i["price_idr"] for i in items)
        return menu
