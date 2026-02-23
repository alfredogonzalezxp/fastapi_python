from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# For SQLite, we need connect_args={"check_same_thread": False}
connect_args = {"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}

# 1. Create the engine (The actual connection to the database file/server)
engine = create_engine(settings.DATABASE_URL, connect_args=connect_args)

# 2. Create a SessionLocal class (A factory for creating database sessions)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 3. Create a get_db function (A dependency to provide a database session)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
