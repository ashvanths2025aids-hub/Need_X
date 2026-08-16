from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.profile import Profile
from app.schemas.profile import ProfileUpdate, ProfileResponse

router = APIRouter(prefix="/api/profile", tags=["profile"])


@router.get("/", response_model=ProfileResponse)
async def get_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found"
        )
    return ProfileResponse(
        id=profile.id,
        user_id=profile.user_id,
        profile_image=profile.profile_image,
        bio=profile.bio,
        location=profile.location,
        verification_status=profile.verification_status.value,
        trust_level=profile.trust_level.value,
        trust_score=int(profile.trust_score)
    )


@router.patch("/", response_model=ProfileResponse)
async def update_profile(
    profile_data: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found"
        )
    
    # Update user fields
    if profile_data.full_name:
        current_user.full_name = profile_data.full_name
    if profile_data.phone:
        # Check if phone is already taken by another user
        from app.repositories.user import UserRepository
        user_repo = UserRepository(db)
        existing_user = user_repo.get_user_by_phone(profile_data.phone)
        if existing_user and existing_user.id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Phone number already registered"
            )
        current_user.phone = profile_data.phone
    
    # Update profile fields
    if profile_data.profile_image is not None:
        profile.profile_image = profile_data.profile_image
    if profile_data.bio is not None:
        profile.bio = profile_data.bio
    if profile_data.location is not None:
        profile.location = profile_data.location
    
    db.commit()
    db.refresh(profile)
    db.refresh(current_user)
    
    return ProfileResponse(
        id=profile.id,
        user_id=profile.user_id,
        profile_image=profile.profile_image,
        bio=profile.bio,
        location=profile.location,
        verification_status=profile.verification_status.value,
        trust_level=profile.trust_level.value,
        trust_score=int(profile.trust_score)
    )
