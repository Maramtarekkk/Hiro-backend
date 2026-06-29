from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Dev default: local SQLite file. For production, swap this for a
# PostgreSQL URL, e.g.:
# SQLALCHEMY_DATABASE_URL = "postgresql://user:password@localhost/hiro"
SQLALCHEMY_DATABASE_URL = "sqlite:///./hiro.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """FastAPI dependency that yields a DB session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
