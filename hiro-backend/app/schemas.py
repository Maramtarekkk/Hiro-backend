from typing import List, Optional

from pydantic import BaseModel, EmailStr


# --- Auth ---

class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# --- Workouts ---

class ExerciseIn(BaseModel):
    exercise_order: int = 1
    exercise_name: str
    sets: Optional[int] = None
    reps: Optional[str] = None
    rest_seconds: Optional[int] = None
    notes: Optional[str] = None


class WorkoutPlanIn(BaseModel):
    name: str
    description: Optional[str] = None
    goal: Optional[str] = None
    difficulty: Optional[str] = None
    duration_minutes: Optional[int] = None
    estimated_calories: Optional[float] = None
    category_id: Optional[int] = None
    exercises: List[ExerciseIn] = []


# --- Meals ---

class IngredientIn(BaseModel):
    name_en: str
    name_ar: Optional[str] = None
    quantity: Optional[float] = None
    unit: Optional[str] = None
    calories: Optional[float] = None
    protein_g: Optional[float] = None
    carbs_g: Optional[float] = None
    fat_g: Optional[float] = None


class MealIn(BaseModel):
    meal_name: str
    calories: Optional[float] = None
    protein_g: Optional[float] = None
    carbs_g: Optional[float] = None
    fat_g: Optional[float] = None
    ingredients: List[IngredientIn] = []


class MealPlanIn(BaseModel):
    name: str
    goal: Optional[str] = None
    target_calories: Optional[float] = None
    category_id: Optional[int] = None
    meals: List[MealIn] = []
