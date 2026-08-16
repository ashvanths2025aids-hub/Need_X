from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class DemandAlertCreate(BaseModel):
    need_request_id: str
    category: str
    location: str
    radius_km: float = Field(..., gt=0)


class DemandAlertResponse(BaseModel):
    id: str
    need_request_id: str
    category: str
    location: str
    radius_km: float
    status: str
    created_at: datetime
    expires_at: Optional[datetime]
    
    class Config:
        from_attributes = True
