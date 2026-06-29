from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship

from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    workout_plans = relationship(
        "WorkoutPlan", back_populates="owner", cascade="all, delete-orphan"
    )
    meal_plans = relationship(
        "MealPlan", back_populates="owner", cascade="all, delete-orphan"
    )


class WorkoutCategory(Base):
    """Global lookup table (not user-owned) — e.g. Strength, Yoga, Cardio."""

    __tablename__ = "workout_categories"

    id = Column(Integer, primary_key=True, index=True)
    name_en = Column(String, nullable=False)
    name_ar = Column(String, nullable=True)
    description = Column(Text, nullable=True)

    plans = relationship("WorkoutPlan", back_populates="category")


class WorkoutPlan(Base):
    __tablename__ = "workout_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    category_id = Column(Integer, ForeignKey("workout_categories.id"), nullable=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    goal = Column(String, nullable=True)
    difficulty = Column(String, nullable=True)
    duration_minutes = Column(Integer, nullable=True)
    estimated_calories = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    owner = relationship("User", back_populates="workout_plans")
    category = relationship("WorkoutCategory", back_populates="plans")
    exercises = relationship(
        "Exercise",
        back_populates="plan",
        cascade="all, delete-orphan",
        order_by="Exercise.exercise_order",
    )


class Exercise(Base):
    __tablename__ = "exercises"

    id = Column(Integer, primary_key=True, index=True)
    workout_plan_id = Column(Integer, ForeignKey("workout_plans.id"), nullable=False)
    exercise_order = Column(Integer, default=1)
    exercise_name = Column(String, nullable=False)
    sets = Column(Integer, nullable=True)
    reps = Column(String, nullable=True)
    rest_seconds = Column(Integer, nullable=True)
    notes = Column(Text, nullable=True)

    plan = relationship("WorkoutPlan", back_populates="exercises")


class MealCategory(Base):
    """Global lookup table (not user-owned) — e.g. Muscle Gain, Weight Loss."""

    __tablename__ = "meal_categories"

    id = Column(Integer, primary_key=True, index=True)
    name_en = Column(String, nullable=False)
    name_ar = Column(String, nullable=True)
    description = Column(Text, nullable=True)

    plans = relationship("MealPlan", back_populates="category")


class MealPlan(Base):
    __tablename__ = "meal_plans"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    category_id = Column(Integer, ForeignKey("meal_categories.id"), nullable=True)
    name = Column(String, nullable=False)
    goal = Column(String, nullable=True)
    target_calories = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    owner = relationship("User", back_populates="meal_plans")
    category = relationship("MealCategory", back_populates="plans")
    meals = relationship(
        "Meal", back_populates="plan", cascade="all, delete-orphan"
    )


class Meal(Base):
    __tablename__ = "meals"

    id = Column(Integer, primary_key=True, index=True)
    meal_plan_id = Column(Integer, ForeignKey("meal_plans.id"), nullable=False)
    meal_name = Column(String, nullable=False)
    calories = Column(Float, nullable=True)
    protein_g = Column(Float, nullable=True)
    carbs_g = Column(Float, nullable=True)
    fat_g = Column(Float, nullable=True)

    plan = relationship("MealPlan", back_populates="meals")
    ingredients = relationship(
        "Ingredient", back_populates="meal", cascade="all, delete-orphan"
    )


class Ingredient(Base):
    __tablename__ = "ingredients"

    id = Column(Integer, primary_key=True, index=True)
    meal_id = Column(Integer, ForeignKey("meals.id"), nullable=False)
    name_en = Column(String, nullable=False)
    name_ar = Column(String, nullable=True)
    quantity = Column(Float, nullable=True)
    unit = Column(String, nullable=True)
    calories = Column(Float, nullable=True)
    protein_g = Column(Float, nullable=True)
    carbs_g = Column(Float, nullable=True)
    fat_g = Column(Float, nullable=True)

    meal = relationship("Meal", back_populates="ingredients")
