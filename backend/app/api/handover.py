from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.booking import Booking
from app.models.handover import Handover
from pyotp import TOTP
from datetime import datetime
import uuid

router = APIRouter(prefix="/api/bookings", tags=["handover"])


@router.post("/{booking_id}/handover/generate")
async def generate_handover_otp(
    booking_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate OTP for handover (owner only)"""
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    if booking.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only owner can generate handover OTP"
        )
    
    if booking.status != "confirmed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Booking must be confirmed to generate handover OTP"
        )
    
    # Generate OTP (6-digit)
    totp = TOTP('base32secret3232', digits=6)
    otp = totp.now()
    
    # Store OTP in booking
    booking.handover_otp = otp
    db.commit()
    
    return {"otp": otp, "message": "Handover OTP generated. Share this with the renter."}


@router.post("/{booking_id}/handover/verify")
async def verify_handover_otp(
    booking_id: str,
    otp: str,
    location: str,
    latitude: float = None,
    longitude: float = None,
    notes: str = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Verify OTP and confirm handover"""
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    # Both owner and renter can verify
    if booking.renter_id != current_user.id and booking.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    if not booking.handover_otp:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No OTP generated for this booking"
        )
    
    if booking.handover_otp != otp:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid OTP"
        )
    
    # Check if handover already confirmed
    if booking.handover_confirmed_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Handover already confirmed"
        )
    
    # Create handover record
    handover = Handover(
        id=str(uuid.uuid4()),
        booking_id=booking_id,
        otp=otp,
        otp_verified_by=current_user.id,
        location=location,
        latitude=latitude,
        longitude=longitude,
        notes=notes,
        confirmed_at=datetime.utcnow()
    )
    
    db.add(handover)
    
    # Update booking status
    booking.status = "active"
    booking.handover_confirmed_at = datetime.utcnow()
    
    db.commit()
    
    return {"message": "Handover confirmed successfully", "status": "active"}


@router.get("/{booking_id}/handover")
async def get_handover_info(
    booking_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get handover information"""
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
    
    handover = db.query(Handover).filter(Handover.booking_id == booking_id).first()
    
    if not handover:
        return {
            "booking_id": booking_id,
            "handover_confirmed": False,
            "otp_generated": booking.handover_otp is not None
        }
    
    return {
        "booking_id": booking_id,
        "handover_confirmed": True,
        "confirmed_at": handover.confirmed_at,
        "location": handover.location,
        "notes": handover.notes
    }
