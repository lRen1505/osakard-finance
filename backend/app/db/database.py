
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, URL
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

from backend.app.db.base import Base


# Load environment variables
BASE_DIR = Path(__file__).resolve().parents[3]
if os.getenv("VERCEL") != "1":
    load_dotenv(BASE_DIR / ".env", interpolate=False)


# Database connection configuration
DATABASE_URL = URL.create(
    drivername="postgresql+psycopg",
    username=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"],
    host=os.environ["DB_HOST"],
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME", "postgres"),
    query={
        "sslmode": os.getenv("DB_SSLMODE", "require")
    }
)


# SQLAlchemy engine
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    **({"poolclass": NullPool} if os.getenv("VERCEL") == "1" else {"pool_size": 2, "max_overflow": 2}),
    hide_parameters=True,
    connect_args={"connect_timeout": 10}
)


# Database session
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)


# Database session dependency
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
