from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from app.core.database import Base


class VerificationStatus(str, enum.Enum):
    UNVERIFIED = "unverified"
    PHONE_VERIFIED = "phone_verified"
    IDENTITY_VERIFIED = "identity_verified"


class TrustLevel(str, enum.Enum):
    NEW = "new"
    GOOD = "good"
    TRUSTED = "trusted"
    HIGHLY_TRUSTED = "highly_trusted"


class Profile(Base):
    __tablename__ = "profiles"

    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), unique=True, nullable=False)
    profile_image = Column(String, nullable=True)
    bio = Column(Text, nullable=True)
    location = Column(String, nullable=True)
    verification_status = Column(Enum(VerificationStatus), default=VerificationStatus.UNVERIFIED)
    trust_level = Column(Enum(TrustLevel), default=TrustLevel.NEW)
    trust_score = Column(String, default="0")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="profile")
