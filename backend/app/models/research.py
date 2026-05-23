
from app.core.db import Base
from sqlalchemy import Column, Integer, String, DateTime, func, ForeignKey, Text, Float, Enum
import enum

class StatusEnum(str, enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    PROCESSING = "processing"


class ResearchHistory(Base):
    __tablename__ = "research_history"

    id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    query = Column(String, nullable=False)

    report = Column(Text, nullable=True)

    status = Column(Enum(StatusEnum), default=StatusEnum.PENDING, nullable=False)

    tokens_used = Column(Integer, default=0)

    cost_estimate= Column(Float, default=0.0)

    created_at = Column(DateTime, server_default=func.now())

    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    research_notes = Column(Text, nullable=True)

    draft_report = Column(Text, nullable=True)

    final_report = Column(Text, nullable=True)

    quality_score = Column(Float, default=0.0)

    sources = Column(Text, nullable=True)

    iterations = Column(Integer, default=0)