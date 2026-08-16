from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class OfferCreate(BaseModel):
    demand_alert_id: str
    asset_id: str
    price: float = Field(..., gt=0)
    availability_confirmed: bool = True
    notes: Optional[str] = Field(None, max_length=500)


class OfferResponse(BaseModel):
    id: str
    demand_alert_id: str
    owner_id: str
    asset_id: str
    price: float
    availability_confirmed: bool
    notes: Optional[str]
    status: str
    created_at: datetime
    asset_name: Optional[str] = None
    owner_name: Optional[str] = None
    
    class Config:
        from_attributes = True
