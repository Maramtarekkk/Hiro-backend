from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from .. import models
from ..database import get_db
from ..serializers import serialize_category
from ..utils import envelope

router = APIRouter(prefix="/api/v2", tags=["Categories"])


@router.get("/categories")
def list_workout_categories(db: Session = Depends(get_db)):
    categories = db.query(models.WorkoutCategory).all()
    return envelope(
        True,
        status.HTTP_200_OK,
        "Workout categories fetched successfully.",
        {"total": len(categories), "items": [serialize_category(c) for c in categories]},
    )


@router.get("/meal-categories")
def list_meal_categories(db: Session = Depends(get_db)):
    categories = db.query(models.MealCategory).all()
    return envelope(
        True,
        status.HTTP_200_OK,
        "Meal categories fetched successfully.",
        {"total": len(categories), "items": [serialize_category(c) for c in categories]},
    )
