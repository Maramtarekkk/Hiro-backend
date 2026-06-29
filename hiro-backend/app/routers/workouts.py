from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from .. import auth, models, schemas
from ..database import get_db
from ..serializers import serialize_workout_plan
from ..utils import envelope

router = APIRouter(prefix="/api/v2/workouts", tags=["Workouts"])


def _get_owned_plan_or_none(db: Session, plan_id: int):
    """Returns (plan, error_response). error_response is None if access is allowed."""
    plan = db.query(models.WorkoutPlan).filter(models.WorkoutPlan.id == plan_id).first()
    if not plan:
        return None, envelope(False, status.HTTP_404_NOT_FOUND, "Workout plan not found.")
    return plan, None


@router.get("")
def list_workouts(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    plans = (
        db.query(models.WorkoutPlan)
        .filter(models.WorkoutPlan.user_id == current_user.id)
        .all()
    )
    return envelope(
        True,
        status.HTTP_200_OK,
        "Workout plans fetched successfully.",
        {"total": len(plans), "items": [serialize_workout_plan(p) for p in plans]},
    )


@router.get("/{plan_id}")
def get_workout(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    plan, error = _get_owned_plan_or_none(db, plan_id)
    if error:
        return error
    if plan.user_id != current_user.id:
        return envelope(False, status.HTTP_403_FORBIDDEN, "You do not have access to this workout plan.")
    return envelope(True, status.HTTP_200_OK, "Workout plan fetched successfully.", serialize_workout_plan(plan))


@router.post("")
def create_workout(
    payload: schemas.WorkoutPlanIn,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    plan = models.WorkoutPlan(
        user_id=current_user.id,
        category_id=payload.category_id,
        name=payload.name,
        description=payload.description,
        goal=payload.goal,
        difficulty=payload.difficulty,
        duration_minutes=payload.duration_minutes,
        estimated_calories=payload.estimated_calories,
    )
    plan.exercises = [models.Exercise(**e.dict()) for e in payload.exercises]

    db.add(plan)
    db.commit()
    db.refresh(plan)
    return envelope(True, status.HTTP_200_OK, "Workout plan created successfully.", serialize_workout_plan(plan))


@router.put("/{plan_id}")
def update_workout(
    plan_id: int,
    payload: schemas.WorkoutPlanIn,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    plan, error = _get_owned_plan_or_none(db, plan_id)
    if error:
        return error
    if plan.user_id != current_user.id:
        return envelope(False, status.HTTP_403_FORBIDDEN, "You do not have access to this workout plan.")

    plan.name = payload.name
    plan.description = payload.description
    plan.goal = payload.goal
    plan.difficulty = payload.difficulty
    plan.duration_minutes = payload.duration_minutes
    plan.estimated_calories = payload.estimated_calories
    plan.category_id = payload.category_id

    plan.exercises.clear()
    plan.exercises = [models.Exercise(**e.dict()) for e in payload.exercises]

    db.commit()
    db.refresh(plan)
    return envelope(True, status.HTTP_200_OK, "Workout plan updated successfully.", serialize_workout_plan(plan))


@router.delete("/{plan_id}")
def delete_workout(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    plan, error = _get_owned_plan_or_none(db, plan_id)
    if error:
        return error
    if plan.user_id != current_user.id:
        return envelope(False, status.HTTP_403_FORBIDDEN, "You do not have access to this workout plan.")

    db.delete(plan)
    db.commit()
    return envelope(True, status.HTTP_200_OK, "Workout plan deleted successfully.", None)
