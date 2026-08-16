from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Float, Boolean, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.core.database import Base


class OfferStatus(str, enum.Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    EXPIRED = "expired"


class Offer(Base):
    __tablename__ = "offers"

    id = Column(String, primary_key=True, index=True)
    demand_alert_id = Column(String, ForeignKey("demand_alerts.id"), nullable=False)
    owner_id = Column(String, ForeignKey("users.id"), nullable=False)
    asset_id = Column(String, ForeignKey("assets.id"), nullable=False)
    price = Column(Float, nullable=False)
    availability_confirmed = Column(Boolean, default=False)
    notes = Column(Text, nullable=True)
    status = Column(Enum(OfferStatus), default=OfferStatus.PENDING)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    demand_alert = relationship("DemandAlert", back_populates="offers")
    owner = relationship("User")
    asset = relationship("Asset")
