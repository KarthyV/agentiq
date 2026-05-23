from app.core.db import Base
from sqlalchemy import Column, Integer, String, DateTime, func, ForeignKey, Boolean

class Session(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    token = Column(String, unique=True, nullable=False)

    is_active = Column(Boolean, default=True)

    expires_at = Column(DateTime, nullable=False)

    created_at = Column(DateTime, server_default=func.now())

    last_activity = Column(DateTime, server_default=func.now(), onupdate=func.now())

