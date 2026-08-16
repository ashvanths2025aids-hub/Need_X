from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.booking import Booking
from app.models.return_model import Return as ReturnModel
from app.models.payment import Deposit
from datetime import datetime
import uuid

router = APIRouter(prefix="/api/bookings", tags=["return"])


@router.post("/{booking_id}/return/request")
async def request_return(
    booking_id: str,
    location: str,
    latitude: float = None,
    longitude: float = None,
    notes: str = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Request return (renter only)"""
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    if booking.renter_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only renter can request return"
        )
    
    if booking.status != "active":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Booking must be active to request return"
        )
    
    # Check if return already requested
    if booking.return_requested_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Return already requested"
        )
    
    # Update booking
    booking.return_requested_at = datetime.utcnow()
    
    db.commit()
    
    return {"message": "Return requested successfully"}


@router.post("/{booking_id}/return/confirm")
async def confirm_return(
    booking_id: str,
    location: str,
    latitude: float = None,
    longitude: float = None,
    notes: str = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Confirm return (owner only)"""
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    if booking.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only owner can confirm return"
        )
    
    if not booking.return_requested_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Return has not been requested yet"
        )
    
    if booking.return_confirmed_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Return already confirmed"
        )
    
    # Create return record
    return_record = ReturnModel(
        id=str(uuid.uuid4()),
        booking_id=booking_id,
        location=location,
        latitude=latitude,
        longitude=longitude,
        notes=notes,
        confirmed_at=datetime.utcnow()
    )
    
    db.add(return_record)
    
    # Update booking status
    booking.status = "completed"
    booking.return_confirmed_at = datetime.utcnow()
    
    # Release deposit automatically (can be adjusted later if needed)
    deposit = db.query(Deposit).filter(Deposit.booking_id == booking_id).first()
    if deposit and deposit.status == "held":
        deposit.status = "released"
        deposit.released_at = datetime.utcnow()
    
    db.commit()
    
    return {"message": "Return confirmed successfully", "status": "completed"}


@router.get("/{booking_id}/return")
async def get_return_info(
    booking_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get return information"""
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
    )
    
    if booking.renter_id != current_user.id and booking.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return_record = db.query(ReturnModel).filter(ReturnModel.booking_id == booking_id).first()
    
    return {
        "booking_id": booking_id,
        "return_requested": booking.return_requested_at is not None,
        "return_requested_at": booking.return_requested_at,
        "return_confirmed": booking.return_confirmed_at is not None,
        "return_confirmed_at": booking.return_confirmed_at,
        "return_details": {
            "location": return_record.location if return_record else None,
            "notes": return_record.notes if return_record else None,
            "confirmed_at": return_record.confirmed_at if return_record else None
        } if return_record else None
    }
