from sqlalchemy import Column, String, DateTime, ForeignKey, Float, Integer, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.core.database import Base


class BookingStatus(str, enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    DISPUTED = "disputed"


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(String, primary_key=True, index=True)
    need_request_id = Column(String, ForeignKey("need_requests.id"), nullable=True)
    asset_id = Column(String, ForeignKey("assets.id"), nullable=False)
    renter_id = Column(String, ForeignKey("users.id"), nullable=False)
    owner_id = Column(String, ForeignKey("users.id"), nullable=False)
    start_time = Column(DateTime(timezone=True), nullable=False)
    end_time = Column(DateTime(timezone=True), nullable=False)
    duration_hours = Column(Integer, nullable=False)
    rental_price = Column(Float, nullable=False)
    deposit = Column(Float, nullable=False)
    platform_fee = Column(Float, default=0)
    total_cost = Column(Float, nullable=False)
    status = Column(Enum(BookingStatus), default=BookingStatus.PENDING)
    handover_otp = Column(String, nullable=True)
    handover_confirmed_at = Column(DateTime(timezone=True), nullable=True)
    return_requested_at = Column(DateTime(timezone=True), nullable=True)
    return_confirmed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    need_request = relationship("NeedRequest")
    asset = relationship("Asset")
    renter = relationship("User", foreign_keys=[renter_id])
    owner = relationship("User", foreign_keys=[owner_id])
    payment = relationship("Payment", back_populates="booking", uselist=False)
    deposit_record = relationship("Deposit", back_populates="booking", uselist=False)
    handover = relationship("Handover", back_populates="booking", uselist=False)
    return_record = relationship("Return", back_populates="booking", uselist=False)
    condition_reports = relationship("ConditionReport", back_populates="booking")
