"""SQLAlchemy engine and session factory.

Using SQLite for local development. To switch to Postgres, change DATABASE_URL in .env to:
  postgresql+psycopg2://user:pass@host:5432/dbname
and add psycopg2-binary to requirements.txt — no other code changes needed.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from app.config import settings

engine = create_engine(
    settings.database_url,
    # SQLite-specific: allow the same connection across threads (needed for FastAPI background tasks)
    connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {},
    echo=False,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Shared declarative base for all ORM models."""
    pass


def init_db() -> None:
    """Create all tables on startup (idempotent)."""
    from app.db import models  # noqa: F401 — import side-effect registers models
    Base.metadata.create_all(bind=engine)
