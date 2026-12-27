from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.core.config import settings

BASE_DIR = Path(__file__).resolve().parents[3]

DATABASE_URL = settings.DATABASE_URL

if not DATABASE_URL:
    DATABASE_PATH = BASE_DIR / "backend" / "truthlens.db"
    DATABASE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"

connect_args = {}

if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
    pool_recycle=300
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
