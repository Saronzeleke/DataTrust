# from sqlalchemy import Column, Integer, String, DateTime
# from backend.database import Base

# class FileHash(Base):
#     __tablename__ = "file_hashes"
#     id = Column(Integer, primary_key=True, index=True)
#     filename = Column(String)
#     file_hash = Column(String, unique=True)
#     created_at = Column(DateTime)
from sqlalchemy import Column, String, Float, DateTime, Integer
from backend.database import Base
import datetime

class FileHash(Base):
    __tablename__ = "file_hashes"
    file_hash = Column(String, primary_key=True)
    metadata_hash = Column(String, nullable=True)
    filename = Column(String, nullable=False)
    trust_score = Column(Float, nullable=False)
    quality_grade = Column(String, nullable=False)
    data_category = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    onchain_tx = Column(String, nullable=True)
    retry_state = Column(String, nullable=True)
    analysis_summary = Column(String, nullable=True)
    file_size_kb = Column(Integer, nullable=True)