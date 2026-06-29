def serialize_exercise(e):
    return {
        "id": e.id,
        "exercise_order": e.exercise_order,
        "exercise_name": e.exercise_name,
        "sets": e.sets,
        "reps": e.reps,
        "rest_seconds": e.rest_seconds,
        "notes": e.notes,
    }


def serialize_category(c):
    if c is None:
        return None
    return {
        "id": c.id,
        "name_en": c.name_en,
        "name_ar": c.name_ar,
        "description": c.description,
    }


def serialize_workout_plan(p):
    return {
        "id": p.id,
        "user_id": p.user_id,
        "name": p.name,
        "description": p.description,
        "goal": p.goal,
        "difficulty": p.difficulty,
        "duration_minutes": p.duration_minutes,
        "estimated_calories": p.estimated_calories,
        "category": serialize_category(p.category),
        "exercise_count": len(p.exercises),
        "exercises": [serialize_exercise(e) for e in p.exercises],
    }


def serialize_ingredient(i):
    return {
        "id": i.id,
        "name_en": i.name_en,
        "name_ar": i.name_ar,
        "quantity": i.quantity,
        "unit": i.unit,
        "calories": i.calories,
        "protein_g": i.protein_g,
        "carbs_g": i.carbs_g,
        "fat_g": i.fat_g,
    }


def serialize_meal(m):
    return {
        "id": m.id,
        "meal_name": m.meal_name,
        "calories": m.calories,
        "protein_g": m.protein_g,
        "carbs_g": m.carbs_g,
        "fat_g": m.fat_g,
        "ingredients": [serialize_ingredient(i) for i in m.ingredients],
    }


def serialize_meal_plan(p):
    return {
        "id": p.id,
        "user_id": p.user_id,
        "name": p.name,
        "goal": p.goal,
        "target_calories": p.target_calories,
        "category": serialize_category(p.category),
        "meals": [serialize_meal(m) for m in p.meals],
    }
