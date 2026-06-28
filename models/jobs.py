from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    type = Column(String(255), nullable=False)
    status = Column(String(100), default="pending", nullable=False)
    payload = Column(JSON, nullable=False)
    result = Column(String(255))
    error = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    retry_count = Column(Integer, default=0)


