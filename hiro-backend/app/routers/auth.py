from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from .. import auth, models, schemas
from ..database import get_db
from ..utils import envelope

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register")
def register(payload: schemas.RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(models.User).filter(models.User.email == payload.email).first()
    if existing:
        return envelope(False, status.HTTP_400_BAD_REQUEST, "Email already registered.")

    user = models.User(
        name=payload.name,
        email=payload.email,
        password_hash=auth.hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = auth.create_access_token({"user_id": user.id})
    return envelope(
        True,
        status.HTTP_200_OK,
        "User registered successfully.",
        {
            "user": {"id": user.id, "name": user.name, "email": user.email},
            "access_token": token,
            "token_type": "bearer",
        },
    )


@router.post("/login")
def login(payload: schemas.LoginRequest, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == payload.email).first()
    if not user or not auth.verify_password(payload.password, user.password_hash):
        return envelope(False, status.HTTP_401_UNAUTHORIZED, "Invalid email or password.")

    token = auth.create_access_token({"user_id": user.id})
    return envelope(
        True,
        status.HTTP_200_OK,
        "Login successful.",
        {
            "user": {"id": user.id, "name": user.name, "email": user.email},
            "access_token": token,
            "token_type": "bearer",
        },
    )
