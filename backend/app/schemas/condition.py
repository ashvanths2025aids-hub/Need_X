from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ConditionReportCreate(BaseModel):
    booking_id: str
    condition_type: str  # before, after
    condition: str  # excellent, good, fair, poor
    notes: Optional[str] = Field(None, max_length=500)
    image_urls: List[str] = Field(default_factory=list)


class ConditionReportResponse(BaseModel):
    id: str
    booking_id: str
    condition_type: str
    condition: str
    notes: Optional[str]
    created_by: str
    created_at: datetime
    images: List[str]
    
    class Config:
        from_attributes = True


class ConditionComparison(BaseModel):
    booking_id: str
    has_differences: bool
    differences: List[str]
    confidence: float
    needs_review: bool
