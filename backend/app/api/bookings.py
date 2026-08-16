from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.booking import Booking
from app.models.asset import Asset
from app.models.offer import Offer
from app.schemas.booking import BookingCreate, BookingResponse
from datetime import datetime, timedelta
import uuid

router = APIRouter(prefix="/api/bookings", tags=["bookings"])


def calculate_duration_hours(start_time: datetime, end_time: datetime) -> int:
    """Calculate duration in hours between two datetimes"""
    delta = end_time - start_time
    return int(delta.total_seconds() / 3600)


def check_availability(asset_id: str, start_time: datetime, end_time: datetime, db: Session) -> bool:
    """Check if asset is available for the given time period"""
    # Check for overlapping bookings
    existing_bookings = db.query(Booking).filter(
        Booking.asset_id == asset_id,
        Booking.status.in_(["confirmed", "active"]),
        Booking.start_time < end_time,
        Booking.end_time > start_time
    ).first()
    
    return existing_bookings is None


@router.post("/", response_model=BookingResponse)
async def create_booking(
    booking_data: BookingCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Verify asset exists and is active
    asset = db.query(Asset).filter(
        Asset.id == booking_data.asset_id,
        Asset.is_active == True
    ).first()
    
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found or not available"
        )
    
    # Prevent booking own asset
    if asset.owner_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot book your own asset"
        )
    
    # Validate time range
    if booking_data.end_time <= booking_data.start_time:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="End time must be after start time"
        )
    
    # Calculate duration
    duration_hours = calculate_duration_hours(booking_data.start_time, booking_data.end_time)
    
    # Check asset duration constraints
    if asset.min_duration_hours and duration_hours < asset.min_duration_hours:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Minimum booking duration is {asset.min_duration_hours} hours"
        )
    
    if asset.max_duration_hours and duration_hours > asset.max_duration_hours:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Maximum booking duration is {asset.max_duration_hours} hours"
        )
    
    # Check availability
    if not check_availability(booking_data.asset_id, booking_data.start_time, booking_data.end_time, db):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Asset is not available for the selected time period"
        )
    
    # Calculate total cost
    total_cost = booking_data.rental_price + booking_data.deposit + booking_data.platform_fee
    
    # Create booking
    booking_id = str(uuid.uuid4())
    booking = Booking(
        id=booking_id,
        asset_id=booking_data.asset_id,
        renter_id=current_user.id,
        owner_id=asset.owner_id,
        start_time=booking_data.start_time,
        end_time=booking_data.end_time,
        duration_hours=duration_hours,
        rental_price=booking_data.rental_price,
        deposit=booking_data.deposit,
        platform_fee=booking_data.platform_fee,
        total_cost=total_cost,
        status="pending"
    )
    
    db.add(booking)
    db.commit()
    db.refresh(booking)
    
    # Get owner and renter names
    owner = db.query(User).filter(User.id == asset.owner_id).first()
    
    return BookingResponse(
        id=booking.id,
        need_request_id=booking.need_request_id,
        asset_id=booking.asset_id,
        renter_id=booking.renter_id,
        owner_id=booking.owner_id,
        start_time=booking.start_time,
        end_time=booking.end_time,
        duration_hours=booking.duration_hours,
        rental_price=booking.rental_price,
        deposit=booking.deposit,
        platform_fee=booking.platform_fee,
        total_cost=booking.total_cost,
        status=booking.status.value,
        handover_otp=booking.handover_otp,
        handover_confirmed_at=booking.handover_confirmed_at,
        return_requested_at=booking.return_requested_at,
        return_confirmed_at=booking.return_confirmed_at,
        created_at=booking.created_at,
        asset_name=asset.name,
        owner_name=owner.full_name if owner else None,
        renter_name=current_user.full_name
    )


@router.get("/", response_model=list[BookingResponse])
async def get_my_bookings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Get bookings where user is either renter or owner
    bookings = db.query(Booking).filter(
        (Booking.renter_id == current_user.id) | (Booking.owner_id == current_user.id)
    ).order_by(Booking.created_at.desc()).all()
    
    result = []
    for booking in bookings:
        asset = db.query(Asset).filter(Asset.id == booking.asset_id).first()
        owner = db.query(User).filter(User.id == booking.owner_id).first()
        renter = db.query(User).filter(User.id == booking.renter_id).first()
        
        result.append(BookingResponse(
            id=booking.id,
            need_request_id=booking.need_request_id,
            asset_id=booking.asset_id,
            renter_id=booking.renter_id,
            owner_id=booking.owner_id,
            start_time=booking.start_time,
            end_time=booking.end_time,
            duration_hours=booking.duration_hours,
            rental_price=booking.rental_price,
            deposit=booking.deposit,
            platform_fee=booking.platform_fee,
            total_cost=booking.total_cost,
            status=booking.status.value,
            handover_otp=booking.handover_otp,
            handover_confirmed_at=booking.handover_confirmed_at,
            return_requested_at=booking.return_requested_at,
            return_confirmed_at=booking.return_confirmed_at,
            created_at=booking.created_at,
            asset_name=asset.name if asset else None,
            owner_name=owner.full_name if owner else None,
            renter_name=renter.full_name if renter else None
        ))
    
    return result


@router.get("/as-renter", response_model=list[BookingResponse])
async def get_bookings_as_renter(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    bookings = db.query(Booking).filter(
        Booking.renter_id == current_user.id
    ).order_by(Booking.created_at.desc()).all()
    
    result = []
    for booking in bookings:
        asset = db.query(Asset).filter(Asset.id == booking.asset_id).first()
        owner = db.query(User).filter(User.id == booking.owner_id).first()
        
        result.append(BookingResponse(
            id=booking.id,
            need_request_id=booking.need_request_id,
            asset_id=booking.asset_id,
            renter_id=booking.renter_id,
            owner_id=booking.owner_id,
            start_time=booking.start_time,
            end_time=booking.end_time,
            duration_hours=booking.duration_hours,
            rental_price=booking.rental_price,
            deposit=booking.deposit,
            platform_fee=booking.platform_fee,
            total_cost=booking.total_cost,
            status=booking.status.value,
            handover_otp=booking.handover_otp,
            handover_confirmed_at=booking.handover_confirmed_at,
            return_requested_at=booking.return_requested_at,
            return_confirmed_at=booking.return_confirmed_at,
            created_at=booking.created_at,
            asset_name=asset.name if asset else None,
            owner_name=owner.full_name if owner else None,
            renter_name=current_user.full_name
        ))
    
    return result


@router.get("/as-owner", response_model=list[BookingResponse])
async def get_bookings_as_owner(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    bookings = db.query(Booking).filter(
        Booking.owner_id == current_user.id
    ).order_by(Booking.created_at.desc()).all()
    
    result = []
    for booking in bookings:
        asset = db.query(Asset).filter(Asset.id == booking.asset_id).first()
        renter = db.query(User).filter(User.id == booking.renter_id).first()
        
        result.append(BookingResponse(
            id=booking.id,
            need_request_id=booking.need_request_id,
            asset_id=booking.asset_id,
            renter_id=booking.renter_id,
            owner_id=booking.owner_id,
            start_time=booking.start_time,
            end_time=booking.end_time,
            duration_hours=booking.duration_hours,
            rental_price=booking.rental_price,
            deposit=booking.deposit,
            platform_fee=booking.platform_fee,
            total_cost=booking.total_cost,
            status=booking.status.value,
            handover_otp=booking.handover_otp,
            handover_confirmed_at=booking.handover_confirmed_at,
            return_requested_at=booking.return_requested_at,
            return_confirmed_at=booking.return_confirmed_at,
            created_at=booking.created_at,
            asset_name=asset.name if asset else None,
            owner_name=current_user.full_name,
            renter_name=renter.full_name if renter else None
        ))
    
    return result


@router.patch("/{booking_id}/confirm")
async def confirm_booking(
    booking_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    # Only owner can confirm booking
    if booking.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the owner can confirm the booking"
        )
    
    if booking.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Booking can only be confirmed when in pending status"
        )
    
    booking.status = "confirmed"
    db.commit()
    
    return {"message": "Booking confirmed successfully"}


@router.patch("/{booking_id}/cancel")
async def cancel_booking(
    booking_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    # Both renter and owner can cancel
    if booking.renter_id != current_user.id and booking.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to cancel this booking"
        )
    
    if booking.status in ["completed", "cancelled"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot cancel a completed or already cancelled booking"
        )
    
    booking.status = "cancelled"
    db.commit()
    
    return {"message": "Booking cancelled successfully"}
