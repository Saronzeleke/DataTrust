# from sqlalchemy import Column, Integer, String, DateTime
# from backend.database import Base

# class FileHash(Base):
#     __tablename__ = "file_hashes"
#     id = Column(Integer, primary_key=True, index=True)
#     filename = Column(String)
#     file_hash = Column(String, unique=True)
#     created_at = Column(DateTime)
from sqlalchemy import Column, String, Float, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv
import logging

logger = logging.getLogger("datatrust.models")

load_dotenv()

Base = declarative_base()

class FileHash(Base):
    __tablename__ = 'file_hashes'
    file_hash = Column(String, primary_key=True)
    analysis_summary = Column(String)
    trust_score = Column(Float)

def create_engine_with_retry(url, max_retries=3, delay=2):
    from sqlalchemy.exc import OperationalError
    import time
    for attempt in range(max_retries):
        try:
            engine = create_engine(url)
            Base.metadata.create_all(engine)
            logger.info("Database engine created successfully")
            return engine
        except OperationalError as e:
            logger.warning(f"Database connection attempt {attempt + 1} failed: {e}")
            if attempt == max_retries - 1:
                logger.error("Max retries reached for database connection")
                raise
            time.sleep(delay ** attempt)
    return None

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///datatrust.db")
engine = create_engine_with_retry(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()