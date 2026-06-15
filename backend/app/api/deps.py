"""Shared FastAPI dependencies (DB session injection)."""
from typing import Generator
from sqlalchemy.orm import Session
from app.db.database import SessionLocal


def get_db() -> Generator[Session, None, None]:
    """Yield a DB session and close it when the request completes."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
