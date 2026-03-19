from sqlalchemy import Column, Integer, String, DateTime, func
from .database import Base

class URL(Base):
    __tablename__ = "urls"

    id         = Column(Integer, primary_key=True, index=True)
    original   = Column(String, nullable=False)
    short_code = Column(String(10), unique=True, index=True)
    clicks     = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())