from pydantic import BaseModel, Field
from typing import Optional


class ProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=100)
    phone: Optional[str] = Field(None, min_length=10, max_length=15)
    profile_image: Optional[str] = None
    bio: Optional[str] = Field(None, max_length=500)
    location: Optional[str] = Field(None, min_length=2, max_length=200)


class ProfileResponse(BaseModel):
    id: str
    user_id: str
    profile_image: Optional[str]
    bio: Optional[str]
    location: Optional[str]
    verification_status: str
    trust_level: str
    trust_score: int
    
    class Config:
        from_attributes = True
