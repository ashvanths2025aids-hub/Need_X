from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Float, Integer, Enum, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.core.database import Base


class AccessMethod(str, enum.Enum):
    RENT = "rent"
    BORROW = "borrow"
    BUY = "buy"
    HIRE = "hire"
    PENDING = "pending"


class NeedStatus(str, enum.Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    MATCHED = "matched"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class NeedRequest(Base):
    __tablename__ = "need_requests"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    original_text = Column(Text, nullable=False)
    item = Column(String, nullable=False)
    category = Column(String, nullable=True)
    date = Column(DateTime(timezone=True), nullable=True)
    start_time = Column(DateTime(timezone=True), nullable=True)
    end_time = Column(DateTime(timezone=True), nullable=True)
    duration_hours = Column(Integer, nullable=True)
    budget = Column(Float, nullable=True)
    location = Column(String, nullable=True)
    radius_km = Column(Float, nullable=True)
    purpose = Column(Text, nullable=True)
    access_method = Column(Enum(AccessMethod), default=AccessMethod.PENDING)
    status = Column(Enum(NeedStatus), default=NeedStatus.DRAFT)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="need_requests")
    requirements = relationship("NeedRequirement", back_populates="need_request", cascade="all, delete-orphan")


class NeedRequirement(Base):
    __tablename__ = "need_requirements"

    id = Column(String, primary_key=True, index=True)
    need_request_id = Column(String, ForeignKey("need_requests.id"), nullable=False)
    key = Column(String, nullable=False)
    value = Column(String, nullable=False)
    is_optional = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    need_request = relationship("NeedRequest", back_populates="requirements")
