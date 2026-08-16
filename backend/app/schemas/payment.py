from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class PaymentCreate(BaseModel):
    booking_id: str
    amount: float = Field(..., gt=0)
    payment_method: str = Field(default="card")  # card, upi, netbanking
    card_number: Optional[str] = None  # In sandbox, this is simulated
    card_expiry: Optional[str] = None
    card_cvv: Optional[str] = None


class PaymentResponse(BaseModel):
    id: str
    booking_id: str
    amount: float
    currency: str
    status: str
    payment_method: str
    transaction_id: Optional[str]
    created_at: datetime
    is_sandbox: bool = True
    
    class Config:
        from_attributes = True


class DepositResponse(BaseModel):
    id: str
    booking_id: str
    amount: float
    status: str
    withheld_amount: float
    reason: Optional[str]
    released_at: Optional[datetime]
    created_at: datetime
    is_sandbox: bool = True
    
    class Config:
        from_attributes = True
