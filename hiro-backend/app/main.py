from fastapi import FastAPI

from .database import Base, engine
from .routers import auth as auth_router
from .routers import categories, meals, workouts

# Creates all tables in hiro.db on first run (no-op if they already exist).
Base.metadata.create_all(bind=engine)

app = FastAPI(title="HIRO Backend (Starter)", version="0.1.0")

app.include_router(auth_router.router)
app.include_router(categories.router)
app.include_router(workouts.router)
app.include_router(meals.router)
app.include_router(meals.search_router)


@app.get("/")
def root():
    return {"message": "HIRO backend is running. Visit /docs for interactive API docs."}
