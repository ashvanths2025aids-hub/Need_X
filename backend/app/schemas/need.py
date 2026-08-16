from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class NeedCreate(BaseModel):
    original_text: str = Field(..., min_length=10, max_length=1000)
    category: Optional[str] = None
    date: Optional[datetime] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    budget: Optional[float] = Field(None, ge=0)
    location: Optional[str] = None
    radius_km: Optional[float] = Field(None, ge=0)


class NeedAnalyze(BaseModel):
    text: str = Field(..., min_length=10, max_length=1000)


class RequirementExtraction(BaseModel):
    item: str
    category: Optional[str]
    date: Optional[str]
    start_time: Optional[str]
    end_time: Optional[str]
    duration_hours: Optional[int]
    budget: Optional[float]
    location: Optional[str]
    radius_km: Optional[float]
    purpose: Optional[str]


class AccessRecommendation(BaseModel):
    method: str  # rent, borrow, buy, hire
    reason: str
    confidence: float


class NeedResponse(BaseModel):
    id: str
    user_id: str
    original_text: str
    item: str
    category: Optional[str]
    date: Optional[datetime]
    start_time: Optional[datetime]
    end_time: Optional[datetime]
    duration_hours: Optional[int]
    budget: Optional[float]
    location: Optional[str]
    radius_km: Optional[float]
    purpose: Optional[str]
    access_method: str
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True
