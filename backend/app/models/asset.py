from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Float, Boolean, Integer, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.core.database import Base


class AssetCondition(str, enum.Enum):
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"


class Asset(Base):
    __tablename__ = "assets"

    id = Column(String, primary_key=True, index=True)
    owner_id = Column(String, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    condition = Column(Enum(AssetCondition), default=AssetCondition.GOOD)
    rental_price = Column(Float, nullable=False)
    deposit = Column(Float, default=0)
    available_for_rent = Column(Boolean, default=True)
    available_for_borrow = Column(Boolean, default=False)
    location = Column(String, nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    pickup_options = Column(String, nullable=True)  # JSON array
    delivery_available = Column(Boolean, default=False)
    delivery_fee = Column(Float, nullable=True)
    rules = Column(Text, nullable=True)
    min_duration_hours = Column(Integer, nullable=True)
    max_duration_hours = Column(Integer, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    owner = relationship("User", back_populates="assets")
    images = relationship("AssetImage", back_populates="asset", cascade="all, delete-orphan")
    availability = relationship("AssetAvailability", back_populates="asset", cascade="all, delete-orphan")


class AssetImage(Base):
    __tablename__ = "asset_images"

    id = Column(String, primary_key=True, index=True)
    asset_id = Column(String, ForeignKey("assets.id"), nullable=False)
    image_url = Column(String, nullable=False)
    is_primary = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    asset = relationship("Asset", back_populates="images")


class AssetCategory(Base):
    __tablename__ = "asset_categories"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(Text, nullable=True)
    parent_id = Column(String, ForeignKey("asset_categories.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class AssetAvailability(Base):
    __tablename__ = "asset_availability"

    id = Column(String, primary_key=True, index=True)
    asset_id = Column(String, ForeignKey("assets.id"), nullable=False)
    start_date = Column(DateTime(timezone=True), nullable=False)
    end_date = Column(DateTime(timezone=True), nullable=False)
    is_available = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    asset = relationship("Asset", back_populates="availability")
