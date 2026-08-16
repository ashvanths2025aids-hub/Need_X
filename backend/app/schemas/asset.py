from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class AssetCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    category: str = Field(..., min_length=2, max_length=100)
    description: str = Field(..., min_length=10, max_length=2000)
    condition: str = Field(default="good")
    rental_price: float = Field(..., gt=0)
    deposit: float = Field(default=0, ge=0)
    available_for_rent: bool = True
    available_for_borrow: bool = False
    location: str = Field(..., min_length=2, max_length=200)
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    pickup_options: List[str] = Field(default_factory=list)
    delivery_available: bool = False
    delivery_fee: Optional[float] = Field(None, ge=0)
    rules: Optional[str] = Field(None, max_length=1000)
    min_duration_hours: Optional[int] = Field(None, gt=0)
    max_duration_hours: Optional[int] = Field(None, gt=0)


class AssetImageCreate(BaseModel):
    image_url: str
    is_primary: bool = False


class AssetAvailabilityCreate(BaseModel):
    start_date: datetime
    end_date: datetime
    is_available: bool = True


class AssetResponse(BaseModel):
    id: str
    owner_id: str
    name: str
    category: str
    description: str
    condition: str
    rental_price: float
    deposit: float
    available_for_rent: bool
    available_for_borrow: bool
    location: str
    latitude: Optional[float]
    longitude: Optional[float]
    pickup_options: List[str]
    delivery_available: bool
    delivery_fee: Optional[float]
    rules: Optional[str]
    min_duration_hours: Optional[int]
    max_duration_hours: Optional[int]
    is_active: bool
    created_at: datetime
    images: List[str]
    
    class Config:
        from_attributes = True


class AssetSearch(BaseModel):
    category: Optional[str] = None
    location: Optional[str] = None
    max_price: Optional[float] = None
    min_price: Optional[float] = None
    available_for_rent: Optional[bool] = None
    available_for_borrow: Optional[bool] = None
    condition: Optional[str] = None
