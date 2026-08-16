from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class BookingCreate(BaseModel):
    asset_id: str
    start_time: datetime
    end_time: datetime
    rental_price: float = Field(..., gt=0)
    deposit: float = Field(default=0, ge=0)
    platform_fee: float = Field(default=0, ge=0)


class BookingResponse(BaseModel):
    id: str
    need_request_id: Optional[str]
    asset_id: str
    renter_id: str
    owner_id: str
    start_time: datetime
    end_time: datetime
    duration_hours: int
    rental_price: float
    deposit: float
    platform_fee: float
    total_cost: float
    status: str
    handover_otp: Optional[str]
    handover_confirmed_at: Optional[datetime]
    return_requested_at: Optional[datetime]
    return_confirmed_at: Optional[datetime]
    created_at: datetime
    asset_name: Optional[str] = None
    owner_name: Optional[str] = None
    renter_name: Optional[str] = None
    
    class Config:
        from_attributes = True
