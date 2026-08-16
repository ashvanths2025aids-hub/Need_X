from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.core.database import Base


class ConditionType(str, enum.Enum):
    BEFORE = "before"
    AFTER = "after"


class ConditionReport(Base):
    __tablename__ = "condition_reports"

    id = Column(String, primary_key=True, index=True)
    booking_id = Column(String, ForeignKey("bookings.id"), nullable=False)
    condition_type = Column(Enum(ConditionType), nullable=False)
    condition = Column(String, nullable=False)  # excellent, good, fair, poor
    notes = Column(Text, nullable=True)
    created_by = Column(String, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    booking = relationship("Booking", back_populates="condition_reports")
    images = relationship("ConditionImage", back_populates="condition_report", cascade="all, delete-orphan")


class ConditionImage(Base):
    __tablename__ = "condition_images"

    id = Column(String, primary_key=True, index=True)
    condition_report_id = Column(String, ForeignKey("condition_reports.id"), nullable=False)
    image_url = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    condition_report = relationship("ConditionReport", back_populates="images")
