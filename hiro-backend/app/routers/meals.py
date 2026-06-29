from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from .. import auth, models, schemas
from ..database import get_db
from ..serializers import serialize_category, serialize_meal_plan
from ..utils import envelope

router = APIRouter(prefix="/api/v2/meals", tags=["Meals"])


def _get_plan_or_none(db: Session, plan_id: int):
    plan = db.query(models.MealPlan).filter(models.MealPlan.id == plan_id).first()
    if not plan:
        return None, envelope(False, status.HTTP_404_NOT_FOUND, "Meal plan not found.")
    return plan, None


@router.get("")
def list_meals(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    plans = (
        db.query(models.MealPlan)
        .filter(models.MealPlan.user_id == current_user.id)
        .all()
    )
    return envelope(
        True,
        status.HTTP_200_OK,
        "Meal plans fetched successfully.",
        {"total": len(plans), "items": [serialize_meal_plan(p) for p in plans]},
    )


@router.get("/{plan_id}")
def get_meal_plan(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    plan, error = _get_plan_or_none(db, plan_id)
    if error:
        return error
    if plan.user_id != current_user.id:
        return envelope(False, status.HTTP_403_FORBIDDEN, "You do not have access to this meal plan.")
    return envelope(True, status.HTTP_200_OK, "Meal plan fetched successfully.", serialize_meal_plan(plan))


@router.post("")
def create_meal_plan(
    payload: schemas.MealPlanIn,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    plan = models.MealPlan(
        user_id=current_user.id,
        category_id=payload.category_id,
        name=payload.name,
        goal=payload.goal,
        target_calories=payload.target_calories,
    )
    plan.meals = [
        models.Meal(
            meal_name=m.meal_name,
            calories=m.calories,
            protein_g=m.protein_g,
            carbs_g=m.carbs_g,
            fat_g=m.fat_g,
            ingredients=[models.Ingredient(**i.dict()) for i in m.ingredients],
        )
        for m in payload.meals
    ]

    db.add(plan)
    db.commit()
    db.refresh(plan)
    return envelope(True, status.HTTP_200_OK, "Meal plan created successfully.", serialize_meal_plan(plan))


@router.put("/{plan_id}")
def update_meal_plan(
    plan_id: int,
    payload: schemas.MealPlanIn,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    plan, error = _get_plan_or_none(db, plan_id)
    if error:
        return error
    if plan.user_id != current_user.id:
        return envelope(False, status.HTTP_403_FORBIDDEN, "You do not have access to this meal plan.")

    plan.name = payload.name
    plan.goal = payload.goal
    plan.target_calories = payload.target_calories
    plan.category_id = payload.category_id

    plan.meals.clear()
    plan.meals = [
        models.Meal(
            meal_name=m.meal_name,
            calories=m.calories,
            protein_g=m.protein_g,
            carbs_g=m.carbs_g,
            fat_g=m.fat_g,
            ingredients=[models.Ingredient(**i.dict()) for i in m.ingredients],
        )
        for m in payload.meals
    ]

    db.commit()
    db.refresh(plan)
    return envelope(True, status.HTTP_200_OK, "Meal plan updated successfully.", serialize_meal_plan(plan))


@router.delete("/{plan_id}")
def delete_meal_plan(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    plan, error = _get_plan_or_none(db, plan_id)
    if error:
        return error
    if plan.user_id != current_user.id:
        return envelope(False, status.HTTP_403_FORBIDDEN, "You do not have access to this meal plan.")

    db.delete(plan)
    db.commit()
    return envelope(True, status.HTTP_200_OK, "Meal plan deleted successfully.", None)


# Separate router (no /api/v2/meals prefix) so this can live at the exact
# path from the original HIRO API reference: /api/v2/meal-search
search_router = APIRouter(prefix="/api/v2", tags=["Meals"])


@search_router.get("/meal-search")
def search_meals(
    name: str = None,
    category_id: int = None,
    page: int = 1,
    per_page: int = 50,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    """Fast lookup over the current user's own meal plans — summary fields
    only, no nested ingredients (matches the original API reference's
    meal-search behaviour)."""
    query = db.query(models.MealPlan).filter(models.MealPlan.user_id == current_user.id)
    if name:
        query = query.filter(models.MealPlan.name.ilike(f"%{name}%"))
    if category_id:
        query = query.filter(models.MealPlan.category_id == category_id)

    total = query.count()
    items = query.offset((page - 1) * per_page).limit(per_page).all()

    return envelope(
        True,
        status.HTTP_200_OK,
        "Meal plans fetched successfully.",
        {
            "page": page,
            "per_page": per_page,
            "total": total,
            "items": [
                {
                    "id": p.id,
                    "name": p.name,
                    "goal": p.goal,
                    "target_calories": p.target_calories,
                    "category": serialize_category(p.category),
                }
                for p in items
            ],
        },
    )
