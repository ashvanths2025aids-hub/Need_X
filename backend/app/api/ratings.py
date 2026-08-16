from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.booking import Booking
from app.models.rating import Rating, TrustScore
from app.models.profile import Profile, TrustLevel
from app.schemas.rating import RatingCreate, RatingResponse, TrustScoreResponse
from datetime import datetime
import uuid

router = APIRouter(prefix="/api/ratings", tags=["ratings"])


def calculate_trust_level(score: float) -> str:
    """Calculate trust level based on score"""
    if score >= 80:
        return "highly_trusted"
    elif score >= 60:
        return "trusted"
    elif score >= 40:
        return "good"
    else:
        return "new"


def update_trust_score(user_id: str, db: Session):
    """Update trust score for a user based on their activity"""
    # Count completed transactions
    completed_bookings = db.query(Booking).filter(
        (Booking.renter_id == user_id) | (Booking.owner_id == user_id),
        Booking.status == "completed"
    ).count()
    
    # Count on-time returns (completed without disputes)
    on_time_returns = db.query(Booking).filter(
        (Booking.renter_id == user_id) | (Booking.owner_id == user_id),
        Booking.status == "completed",
        Booking.return_confirmed_at.isnot(None)
    ).count()
    
    # Count cancellations
    cancellations = db.query(Booking).filter(
        (Booking.renter_id == user_id) | (Booking.owner_id == user_id),
        Booking.status == "cancelled"
    ).count()
    
    # Count disputes (simplified - bookings with condition differences)
    from app.models.condition import ConditionReport
    disputes = db.query(Booking).join(ConditionReport).filter(
        (Booking.renter_id == user_id) | (Booking.owner_id == user_id),
        Booking.status == "completed"
    ).count()
    
    # Calculate score (simplified formula)
    base_score = 50
    transaction_bonus = min(completed_bookings * 2, 30)
    on_time_bonus = min(on_time_returns * 1, 10)
    cancellation_penalty = min(cancellations * 5, 20)
    dispute_penalty = min(disputes * 10, 30)
    
    final_score = base_score + transaction_bonus + on_time_bonus - cancellation_penalty - dispute_penalty
    final_score = max(0, min(100, final_score))
    
    # Update or create trust score record
    trust_record = db.query(TrustScore).filter(TrustScore.user_id == user_id).first()
    
    if trust_record:
        trust_record.score = final_score
        trust_record.completed_transactions = completed_bookings
        trust_record.on_time_returns = on_time_returns
        trust_record.cancellations = cancellations
        trust_record.disputes = disputes
        trust_record.last_calculated_at = datetime.utcnow()
    else:
        trust_record = TrustScore(
            id=str(uuid.uuid4()),
            user_id=user_id,
            score=final_score,
            completed_transactions=completed_bookings,
            on_time_returns=on_time_returns,
            cancellations=cancellations,
            disputes=disputes
        )
        db.add(trust_record)
    
    # Update profile trust level
    profile = db.query(Profile).filter(Profile.user_id == user_id).first()
    if profile:
        profile.trust_level = TrustLevel(calculate_trust_level(final_score))
        profile.trust_score = str(final_score)
    
    db.commit()


@router.post("/", response_model=RatingResponse)
async def create_rating(
    rating_data: RatingCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Verify booking exists and is completed
    booking = db.query(Booking).filter(Booking.id == rating_data.booking_id).first()
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    if booking.status != "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only rate completed bookings"
        )
    
    # Verify user is part of the booking
    if booking.renter_id != current_user.id and booking.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You must be part of the booking to rate"
        )
    
    # Verify target user is the other party
    if rating_data.to_user_id not in [booking.renter_id, booking.owner_id]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only rate the other party in the booking"
        )
    
    if rating_data.to_user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot rate yourself"
        )
    
    # Check if rating already exists
    existing = db.query(Rating).filter(
        Rating.from_user_id == current_user.id,
        Rating.booking_id == rating_data.booking_id
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already rated this booking"
        )
    
    # Create rating
    rating = Rating(
        id=str(uuid.uuid4()),
        from_user_id=current_user.id,
        to_user_id=rating_data.to_user_id,
        booking_id=rating_data.booking_id,
        overall_rating=rating_data.overall_rating,
        communication=rating_data.communication,
        accuracy=rating_data.accuracy,
        care=rating_data.care,
        timeliness=rating_data.timeliness,
        comment=rating_data.comment
    )
    
    db.add(rating)
    
    # Update trust scores for both users
    update_trust_score(rating_data.to_user_id, db)
    update_trust_score(current_user.id, db)
    
    db.commit()
    db.refresh(rating)
    
    # Get user names
    from_user = db.query(User).filter(User.id == current_user.id).first()
    to_user = db.query(User).filter(User.id == rating_data.to_user_id).first()
    
    return RatingResponse(
        id=rating.id,
        from_user_id=rating.from_user_id,
        to_user_id=rating.to_user_id,
        booking_id=rating.booking_id,
        overall_rating=rating.overall_rating,
        communication=rating.communication,
        accuracy=rating.accuracy,
        care=rating.care,
        timeliness=rating.timeliness,
        comment=rating.comment,
        created_at=rating.created_at,
        from_user_name=from_user.full_name if from_user else None,
        to_user_name=to_user.full_name if to_user else None
    )


@router.get("/user/{user_id}", response_model=list[RatingResponse])
async def get_user_ratings(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get ratings received by a user"""
    ratings = db.query(Rating).filter(
        Rating.to_user_id == user_id
    ).order_by(Rating.created_at.desc()).all()
    
    result = []
    for rating in ratings:
        from_user = db.query(User).filter(User.id == rating.from_user_id).first()
        to_user = db.query(User).filter(User.id == rating.to_user_id).first()
        
        result.append(RatingResponse(
            id=rating.id,
            from_user_id=rating.from_user_id,
            to_user_id=rating.to_user_id,
            booking_id=rating.booking_id,
            overall_rating=rating.overall_rating,
            communication=rating.communication,
            accuracy=rating.accuracy,
            care=rating.care,
            timeliness=rating.timeliness,
            comment=rating.comment,
            created_at=rating.created_at,
            from_user_name=from_user.full_name if from_user else None,
            to_user_name=to_user.full_name if to_user else None
        ))
    
    return result


@router.get("/user/{user_id}/trust-score", response_model=TrustScoreResponse)
async def get_user_trust_score(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get trust score for a user"""
    trust_record = db.query(TrustScore).filter(TrustScore.user_id == user_id).first()
    
    if not trust_record:
        # Create initial trust score
        trust_record = TrustScore(
            id=str(uuid.uuid4()),
            user_id=user_id,
            score=0,
            completed_transactions=0,
            on_time_returns=0,
            cancellations=0,
            disputes=0
        )
        db.add(trust_record)
        db.commit()
        db.refresh(trust_record)
    
    profile = db.query(Profile).filter(Profile.user_id == user_id).first()
    trust_level = profile.trust_level.value if profile else "new"
    
    return TrustScoreResponse(
        user_id=trust_record.user_id,
        score=trust_record.score,
        completed_transactions=trust_record.completed_transactions,
        on_time_returns=trust_record.on_time_returns,
        cancellations=trust_record.cancellations,
        disputes=trust_record.disputes,
        trust_level=trust_level
    )


@router.get("/my-given", response_model=list[RatingResponse])
async def get_my_given_ratings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get ratings given by current user"""
    ratings = db.query(Rating).filter(
        Rating.from_user_id == current_user.id
    ).order_by(Rating.created_at.desc()).all()
    
    result = []
    for rating in ratings:
        from_user = db.query(User).filter(User.id == rating.from_user_id).first()
        to_user = db.query(User).filter(User.id == rating.to_user_id).first()
        
        result.append(RatingResponse(
            id=rating.id,
            from_user_id=rating.from_user_id,
            to_user_id=rating.to_user_id,
            booking_id=rating.booking_id,
            overall_rating=rating.overall_rating,
            communication=rating.communication,
            accuracy=rating.accuracy,
            care=rating.care,
            timeliness=rating.timeliness,
            comment=rating.comment,
            created_at=rating.created_at,
            from_user_name=from_user.full_name if from_user else None,
            to_user_name=to_user.full_name if to_user else None
        ))
    
    return result
