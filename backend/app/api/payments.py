from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.booking import Booking
from app.models.payment import Payment, Deposit
from app.schemas.payment import PaymentCreate, PaymentResponse, DepositResponse
from datetime import datetime
import uuid
import random

router = APIRouter(prefix="/api/payments", tags=["payments"])


@router.post("/create", response_model=PaymentResponse)
async def create_payment(
    payment_data: PaymentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Verify booking exists and belongs to user (as renter)
    booking = db.query(Booking).filter(
        Booking.id == payment_data.booking_id,
        Booking.renter_id == current_user.id
    ).first()
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found or you don't have permission"
        )
    
    # Check if payment already exists
    existing = db.query(Payment).filter(
        Payment.booking_id == payment_data.booking_id
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Payment already exists for this booking"
        )
    
    # Simulate payment processing (sandbox mode)
    # In production, this would call a real payment gateway
    transaction_id = f"TXN{uuid.uuid4().hex[:12].upper()}"
    
    # Simulate success/failure (90% success rate in sandbox)
    success = random.random() < 0.9
    payment_status = "successful" if success else "failed"
    
    # Create payment record
    payment = Payment(
        id=str(uuid.uuid4()),
        booking_id=payment_data.booking_id,
        amount=payment_data.amount,
        currency="INR",
        status=payment_status,
        payment_method=payment_data.payment_method,
        transaction_id=transaction_id if success else None,
        gateway_response=f"Sandbox simulation - {payment_status}"
    )
    
    db.add(payment)
    
    # If payment successful, update booking status
    if success:
        booking.status = "confirmed"
        # Create deposit record
        deposit = Deposit(
            id=str(uuid.uuid4()),
            booking_id=payment_data.booking_id,
            amount=booking.deposit,
            status="held"
        )
        db.add(deposit)
    
    db.commit()
    db.refresh(payment)
    
    return PaymentResponse(
        id=payment.id,
        booking_id=payment.booking_id,
        amount=payment.amount,
        currency=payment.currency,
        status=payment.status.value,
        payment_method=payment.payment_method,
        transaction_id=payment.transaction_id,
        created_at=payment.created_at,
        is_sandbox=True
    )


@router.post("/mock-confirm")
async def mock_confirm_payment(
    booking_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Sandbox-only endpoint to force confirm a payment for testing"""
    booking = db.query(Booking).filter(
        Booking.id == booking_id,
        Booking.renter_id == current_user.id
    ).first()
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    # Check if payment already exists
    existing = db.query(Payment).filter(
        Payment.booking_id == booking_id
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Payment already exists"
        )
    
    # Create successful payment
    transaction_id = f"MOCK{uuid.uuid4().hex[:12].upper()}"
    payment = Payment(
        id=str(uuid.uuid4()),
        booking_id=booking_id,
        amount=booking.total_cost,
        currency="INR",
        status="successful",
        payment_method="mock",
        transaction_id=transaction_id,
        gateway_response="Mock payment - forced success"
    )
    
    db.add(payment)
    
    # Update booking status
    booking.status = "confirmed"
    
    # Create deposit
    deposit = Deposit(
        id=str(uuid.uuid4()),
        booking_id=booking_id,
        amount=booking.deposit,
        status="held"
    )
    db.add(deposit)
    
    db.commit()
    
    return {"message": "Mock payment confirmed successfully", "transaction_id": transaction_id}


@router.get("/{payment_id}", response_model=PaymentResponse)
async def get_payment(
    payment_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )
    
    # Verify user has access (renter or owner of booking)
    booking = db.query(Booking).filter(Booking.id == payment.booking_id).first()
    if booking.renter_id != current_user.id and booking.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return PaymentResponse(
        id=payment.id,
        booking_id=payment.booking_id,
        amount=payment.amount,
        currency=payment.currency,
        status=payment.status.value,
        payment_method=payment.payment_method,
        transaction_id=payment.transaction_id,
        created_at=payment.created_at,
        is_sandbox=True
    )


@router.get("/booking/{booking_id}/deposit", response_model=DepositResponse)
async def get_deposit(
    booking_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    deposit = db.query(Deposit).filter(Deposit.booking_id == booking_id).first()
    
    if not deposit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deposit not found"
        )
    
    # Verify access
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if booking.renter_id != current_user.id and booking.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return DepositResponse(
        id=deposit.id,
        booking_id=deposit.booking_id,
        amount=deposit.amount,
        status=deposit.status.value,
        withheld_amount=deposit.withheld_amount,
        reason=deposit.reason,
        released_at=deposit.released_at,
        created_at=deposit.created_at,
        is_sandbox=True
    )


@router.patch("/booking/{booking_id}/deposit/release")
async def release_deposit(
    booking_id: str,
    withheld_amount: float = 0,
    reason: str = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Release deposit (owner only)"""
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    if booking.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only owner can release deposit"
        )
    
    deposit = db.query(Deposit).filter(Deposit.booking_id == booking_id).first()
    
    if not deposit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Deposit not found"
        )
    
    if deposit.status != "held":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Deposit is not in held status"
        )
    
    if withheld_amount > 0:
        deposit.status = "partially_withheld"
        deposit.withheld_amount = withheld_amount
        deposit.reason = reason
    else:
        deposit.status = "released"
    
    deposit.released_at = datetime.utcnow()
    db.commit()
    
    return {"message": "Deposit released successfully"}
