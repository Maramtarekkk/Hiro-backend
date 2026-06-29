# HIRO Backend — Starter (Auth + Workouts + Meals + Categories)

A working FastAPI backend implementing:
- **Authentication** — register/login, JWT-based.
- **Workouts module** — full CRUD, every plan owned by a `user_id`.
- **Meals module** — full CRUD, every plan owned by a `user_id`, plus a
  `meal-search` summary endpoint.
- **Categories** — global lookup endpoints (`/api/v2/categories`,
  `/api/v2/meal-categories`) that plans can optionally link to via
  `category_id`.
- **Ownership enforcement** — a user can only view/edit/delete their own
  plans. Anyone else gets `403 Forbidden`.
- **Standard response envelope** on every endpoint:
  `{ "success", "status", "message", "data" }`.

This has been tested end-to-end. It's a clean starting point, not the
finished product — see "What's next" below.

⚠️ **Important note on content:** the API reference PDF only contains
*example* values to illustrate the response shape — it is not a real
catalog. The seed script (`app/seed.py`) now plants exactly those example
values (the "Upper Body Strength" workout and "High-Protein Day" meal
plan, word-for-word from the PDF's sections 2.2/2.3) under a separate demo
account, purely so you have one real, traceable example to look at and
test against:
```
email: demo@hiro.pro
password: demo-password-change-me
```
This is still not a production catalog — there's exactly one demo workout
and one demo meal plan. The real content (dozens/hundreds of
workouts/meals/ingredients) doesn't exist anywhere in this project's docs
or Drive folder yet, and is the single biggest open question before this
can go live.

The category names: "Yoga" is the one category name actually observed in
the HIRO Drive folder structure (Exercise Videos/06_Yoga). "Strength" and
"Muscle Gain" come from the PDF's own examples. The rest (Cardio, Mobility,
Weight Loss, Maintenance) are reasonable placeholders. **Confirm the real,
full category list with your manager before production.**

## 1. Setup

```bash
cd hiro-backend
pip install -r requirements.txt
```

## 2. Run

```bash
python -m app.seed          # one-time: populates placeholder categories
uvicorn app.main:app --reload
```

The API is now at `http://127.0.0.1:8000`.
Open `http://127.0.0.1:8000/docs` for interactive Swagger docs.

A local SQLite file `hiro.db` is created automatically on first run. Delete
it any time to reset all data (you'll need to re-run the seed script after).

## 3. Try it

### Option A — Swagger UI (`/docs`)
1. Call `POST /auth/register` (or `/auth/login`) via "Try it out" → "Execute".
2. Copy the `access_token` value from the response.
3. Click the green **Authorize** button at the top of the page.
4. Paste just the token (no need to type "Bearer ", Swagger adds it
   automatically) into the **Value** field → **Authorize** → **Close**.
5. Now every protected endpoint (workouts, meals) will send that token
   automatically when you click "Try it out".
6. `GET /api/v2/categories` and `/api/v2/meal-categories` don't need a
   token — they're public lookups, same as the original API reference.

### Option B — curl

**Register:**
```bash
curl -X POST http://127.0.0.1:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Maram","email":"maram@example.com","password":"pass123"}'
```
Copy the `access_token` from the response.

**Create a workout plan, linked to a category (use the token from above):**
```bash
curl -X POST http://127.0.0.1:8000/api/v2/workouts \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer PASTE_TOKEN_HERE" \
  -d '{"name":"Upper Body Strength","category_id":1,"goal":"BM","difficulty":"intermediate","duration_minutes":45,"exercises":[{"exercise_order":1,"exercise_name":"Barbell Bench Press","sets":4,"reps":"8-10","rest_seconds":90}]}'
```

**List your own workouts:**
```bash
curl http://127.0.0.1:8000/api/v2/workouts \
  -H "Authorization: Bearer PASTE_TOKEN_HERE"
```

**Search your own meal plans by name:**
```bash
curl "http://127.0.0.1:8000/api/v2/meal-search?name=Light" \
  -H "Authorization: Bearer PASTE_TOKEN_HERE"
```

Endpoints follow the same CRUD pattern for meals at `/api/v2/meals`.

## 4. Project structure

```
app/
  main.py          # FastAPI app, wires up routers, creates DB tables
  database.py      # SQLAlchemy engine/session (SQLite by default)
  models.py        # User, WorkoutPlan, Exercise, MealPlan, Meal, Ingredient,
                    # WorkoutCategory, MealCategory
  schemas.py       # Pydantic request schemas
  auth.py          # password hashing, JWT issue/verify, get_current_user
  utils.py         # the {success,status,message,data} envelope helper
  serializers.py    # turns DB objects into response dicts
  seed.py          # populates placeholder categories (see warning above)
  routers/
    auth.py        # POST /auth/register, POST /auth/login
    categories.py  # GET /api/v2/categories, GET /api/v2/meal-categories
    workouts.py    # GET/POST /api/v2/workouts, GET/PUT/DELETE /api/v2/workouts/{id}
    meals.py       # GET/POST /api/v2/meals, GET/PUT/DELETE /api/v2/meals/{id},
                    # GET /api/v2/meal-search
```

## 5. Before this goes to production

- **Move `SECRET_KEY`** (in `app/auth.py`) into an environment variable —
  it's currently a placeholder string in the code.
- **Switch the database** from SQLite to PostgreSQL by changing
  `SQLALCHEMY_DATABASE_URL` in `app/database.py`. Everything else (models,
  routers) stays the same since SQLAlchemy abstracts the engine.
- **Confirm and replace the seeded category names** — see the warning at
  the top of this file.
- **Get the real workout/meal/exercise/ingredient content from somewhere**
  — it isn't in the project Drive folder or the API reference PDF. This is
  the single biggest open question blocking real usage of this backend.
- **Add the Achievements module** if it's confirmed in scope (it has its own
  recalculate-on-request logic, separate from this CRUD pattern).
- **Add automated tests** (pytest) instead of the manual curl checks used to
  validate this starter.

