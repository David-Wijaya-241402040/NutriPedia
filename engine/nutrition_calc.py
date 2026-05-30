from engine.config import ACTIVITY_MULTIPLIERS, MEAL_DISTRIBUTION

def calculate_bmr(weight_kg: float, height_cm: float, age: int, gender: str) -> float:
    """Mifflin-St Jeor equation (more accurate than Harris-Benedict)."""
    if gender.lower() in ["male", "laki-laki", "l"]:
        return 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
    else:
        return 10 * weight_kg + 6.25 * height_cm - 5 * age - 161

def calculate_tdee(bmr: float, activity_level: str) -> float:
    return bmr * ACTIVITY_MULTIPLIERS[activity_level]["factor"]

def get_meal_calories(tdee: float, meal_type: str = "lunch") -> float:
    return tdee * MEAL_DISTRIBUTION.get(meal_type, 0.35)
