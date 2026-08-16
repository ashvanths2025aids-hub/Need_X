from sqlalchemy import Column, String, DateTime, ForeignKey, Integer, Text, Float
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Rating(Base):
    __tablename__ = "ratings"

    id = Column(String, primary_key=True, index=True)
    from_user_id = Column(String, ForeignKey("users.id"), nullable=False)
    to_user_id = Column(String, ForeignKey("users.id"), nullable=False)
    booking_id = Column(String, ForeignKey("bookings.id"), nullable=False)
    overall_rating = Column(Integer, nullable=False)  # 1-5
    communication = Column(Integer, nullable=True)
    accuracy = Column(Integer, nullable=True)
    care = Column(Integer, nullable=True)
    timeliness = Column(Integer, nullable=True)
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    from_user = relationship("User", foreign_keys=[from_user_id])
    to_user = relationship("User", foreign_keys=[to_user_id])
    booking = relationship("Booking")


class TrustScore(Base):
    __tablename__ = "trust_scores"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), unique=True, nullable=False)
    score = Column(Float, default=0)
    completed_transactions = Column(Integer, default=0)
    on_time_returns = Column(Integer, default=0)
    cancellations = Column(Integer, default=0)
    disputes = Column(Integer, default=0)
    last_calculated_at = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User")
