from sqlalchemy import Column, String, DateTime, ForeignKey, Float, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.core.database import Base


class DemandStatus(str, enum.Enum):
    ACTIVE = "active"
    FULFILLED = "fulfilled"
    EXPIRED = "expired"


class DemandAlert(Base):
    __tablename__ = "demand_alerts"

    id = Column(String, primary_key=True, index=True)
    need_request_id = Column(String, ForeignKey("need_requests.id"), nullable=False)
    category = Column(String, nullable=False)
    location = Column(String, nullable=False)
    radius_km = Column(Float, nullable=False)
    status = Column(Enum(DemandStatus), default=DemandStatus.ACTIVE)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=True)

    need_request = relationship("NeedRequest")
    offers = relationship("Offer", back_populates="demand_alert")
