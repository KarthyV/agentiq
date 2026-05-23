from app.core.db import Base
from sqlalchemy import Column, Integer, String, Boolean, DateTime, func




class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)

    email = Column(String, unique=True, nullable=False)

    hashed_password = Column(String, nullable=False)

    full_name = Column(String, nullable=True)

    subscription_tier = Column(String, nullable=False, default="free")

    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime, server_default=func.now())

    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
