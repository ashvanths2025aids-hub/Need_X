from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class RatingCreate(BaseModel):
    to_user_id: str
    booking_id: str
    overall_rating: int = Field(..., ge=1, le=5)
    communication: Optional[int] = Field(None, ge=1, le=5)
    accuracy: Optional[int] = Field(None, ge=1, le=5)
    care: Optional[int] = Field(None, ge=1, le=5)
    timeliness: Optional[int] = Field(None, ge=1, le=5)
    comment: Optional[str] = Field(None, max_length=500)


class RatingResponse(BaseModel):
    id: str
    from_user_id: str
    to_user_id: str
    booking_id: str
    overall_rating: int
    communication: Optional[int]
    accuracy: Optional[int]
    care: Optional[int]
    timeliness: Optional[int]
    comment: Optional[str]
    created_at: datetime
    from_user_name: Optional[str] = None
    to_user_name: Optional[str] = None
    
    class Config:
        from_attributes = True


class TrustScoreResponse(BaseModel):
    user_id: str
    score: float
    completed_transactions: int
    on_time_returns: int
    cancellations: int
    disputes: int
    trust_level: str
