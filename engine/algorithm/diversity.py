def ingredient_overlap(combo_a: list, combo_b: list) -> float:
    """Jaccard similarity of two combos."""
    set_a, set_b = set(combo_a), set(combo_b)
    if not set_a and not set_b:
        return 1.0
    return len(set_a & set_b) / len(set_a | set_b)

def select_diverse_top3(ranked_combos: list) -> list:
    """
    Greedy diversity selection: pick top-scoring combo, then next combo
    that is sufficiently different from already-selected ones.
    Ensures TOP-3 menus look different (anti-boring).
    """
    if len(ranked_combos) <= 3:
        return ranked_combos

    selected = [ranked_combos[0]]
    for combo in ranked_combos[1:]:
        if len(selected) >= 3:
            break
        keys = combo["combo_keys"]
        max_sim = max(ingredient_overlap(keys, s["combo_keys"]) for s in selected)
        # Accept if similarity < 0.5 (less than 50% overlap)
        if max_sim < 0.50:
            selected.append(combo)

    # If still < 3, fill with next best even if similar
    for combo in ranked_combos:
        if len(selected) >= 3:
            break
        if combo not in selected:
            selected.append(combo)

    return selected[:3]
