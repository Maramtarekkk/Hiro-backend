"""Seeds:
1. Placeholder lookup categories (so /api/v2/categories and
   /api/v2/meal-categories aren't empty during development).
2. ONE demo workout plan and ONE demo meal plan, using the exact example
   values published in Izar Solutions' "HIRO API Reference" PDF
   (sections 2.2 and 2.3). These are the only concrete content examples
   that exist anywhere in the project's documentation — they are
   illustrative examples from the doc, NOT a real production catalog.
   They're seeded under a separate "demo" account so they don't get mixed
   up with real user data.

Category names: "Yoga" is the one category name actually observed in the
HIRO Drive folder structure (Exercise Videos/06_Yoga). "Strength" and
"Muscle Gain" come from the PDF's own examples. The rest (Cardio,
Mobility, Weight Loss, Maintenance) are reasonable placeholders. Confirm
the real, full list with the team before production.

Run with:  python -m app.seed
"""

import bcrypt

from .database import Base, SessionLocal, engine
from .models import (
    Exercise,
    Ingredient,
    Meal,
    MealCategory,
    MealPlan,
    User,
    WorkoutCategory,
    WorkoutPlan,
)

Base.metadata.create_all(bind=engine)

WORKOUT_CATEGORIES = [
    ("Strength", "قوة", "Resistance training focused on building muscle and strength."),
    ("Cardio", "كارديو", "Aerobic conditioning to improve endurance and heart health."),
    ("Yoga", "يوغا", "Flexibility, balance, and mindfulness-based movement."),
    ("Mobility", "مرونة", "Joint mobility and recovery-focused movement."),
]

MEAL_CATEGORIES = [
    ("Muscle Gain", "بناء العضلات", "Higher-protein, calorie-surplus meal plans."),
    ("Weight Loss", "فقدان الوزن", "Calorie-deficit meal plans for fat loss."),
    ("Maintenance", "المحافظة على الوزن", "Balanced meal plans to maintain current weight."),
]

DEMO_EMAIL = "demo@hiro.pro"
DEMO_PASSWORD = "demo-password-change-me"


def run():
    db = SessionLocal()
    try:
        if db.query(WorkoutCategory).count() == 0:
            for name_en, name_ar, description in WORKOUT_CATEGORIES:
                db.add(WorkoutCategory(name_en=name_en, name_ar=name_ar, description=description))
            db.commit()
            print(f"Seeded {len(WORKOUT_CATEGORIES)} workout categories.")
        else:
            print("Workout categories already exist — skipped.")

        if db.query(MealCategory).count() == 0:
            for name_en, name_ar, description in MEAL_CATEGORIES:
                db.add(MealCategory(name_en=name_en, name_ar=name_ar, description=description))
            db.commit()
            print(f"Seeded {len(MEAL_CATEGORIES)} meal categories.")
        else:
            print("Meal categories already exist — skipped.")

        demo_user = db.query(User).filter(User.email == DEMO_EMAIL).first()
        if demo_user is None:
            demo_user = User(
                name="HIRO Demo Account",
                email=DEMO_EMAIL,
                password_hash=bcrypt.hashpw(
                    DEMO_PASSWORD.encode("utf-8"), bcrypt.gensalt()
                ).decode("utf-8"),
            )
            db.add(demo_user)
            db.commit()
            db.refresh(demo_user)
            print(f"Created demo account ({DEMO_EMAIL} / {DEMO_PASSWORD}).")
        else:
            print("Demo account already exists — skipped.")

        if db.query(WorkoutPlan).filter(WorkoutPlan.user_id == demo_user.id).count() == 0:
            strength = db.query(WorkoutCategory).filter(WorkoutCategory.name_en == "Strength").first()
            demo_workout = WorkoutPlan(
                user_id=demo_user.id,
                category_id=strength.id if strength else None,
                name="Upper Body Strength",
                description="A 45-minute upper-body session.",
                goal="BM",
                difficulty="intermediate",
                duration_minutes=45,
                estimated_calories=320.0,
            )
            demo_workout.exercises = [
                Exercise(
                    exercise_order=1,
                    exercise_name="Barbell Bench Press",
                    sets=4,
                    reps="8-10",
                    rest_seconds=90,
                    notes="Controlled tempo.",
                )
            ]
            db.add(demo_workout)
            db.commit()
            print("Seeded 1 demo workout plan (from PDF example, section 2.2).")
        else:
            print("Demo workout plan already exists — skipped.")

        if db.query(MealPlan).filter(MealPlan.user_id == demo_user.id).count() == 0:
            muscle_gain = db.query(MealCategory).filter(MealCategory.name_en == "Muscle Gain").first()
            demo_meal_plan = MealPlan(
                user_id=demo_user.id,
                category_id=muscle_gain.id if muscle_gain else None,
                name="High-Protein Day",
                goal="BM",
                target_calories=2100.0,
            )
            demo_meal_plan.meals = [
                Meal(
                    meal_name="Grilled Chicken & Rice",
                    calories=620.0,
                    protein_g=52.0,
                    carbs_g=61.0,
                    fat_g=14.0,
                    ingredients=[
                        Ingredient(
                            name_en="Chicken Breast",
                            name_ar="صدر دجاج",
                            quantity=200.0,
                            unit="g",
                            calories=330.0,
                            protein_g=62.0,
                            carbs_g=0.0,
                            fat_g=7.0,
                        )
                    ],
                )
            ]
            db.add(demo_meal_plan)
            db.commit()
            print("Seeded 1 demo meal plan (from PDF example, section 2.3).")
        else:
            print("Demo meal plan already exists — skipped.")

    finally:
        db.close()


if __name__ == "__main__":
    run()
