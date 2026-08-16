from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import create_access_token, create_refresh_token
from app.repositories.user import UserRepository
from app.schemas.auth import UserRegister, UserLogin, Token, UserResponse, UserWithProfile
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.profile import Profile
from typing import Optional

router = APIRouter(prefix="/api/auth", tags=["authentication"])


@router.post("/register", response_model=Token)
async def register(user_data: UserRegister, db: Session = Depends(get_db)):
    user_repo = UserRepository(db)
    
    # Check if email already exists
    if user_repo.get_user_by_email(user_data.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Check if phone already exists
    if user_repo.get_user_by_phone(user_data.phone):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Phone number already registered"
        )
    
    # Create user
    user = user_repo.create_user(
        email=user_data.email,
        phone=user_data.phone,
        password=user_data.password,
        full_name=user_data.full_name
    )
    
    # Update profile location
    profile = db.query(Profile).filter(Profile.user_id == user.id).first()
    if profile:
        profile.location = user_data.location
        db.commit()
    
    # Create tokens
    access_token = create_access_token(data={"sub": user.id, "email": user.email})
    refresh_token = create_refresh_token(data={"sub": user.id})
    
    return Token(
        access_token=access_token,
        refresh_token=refresh_token
    )


@router.post("/login", response_model=Token)
async def login(user_data: UserLogin, db: Session = Depends(get_db)):
    user_repo = UserRepository(db)
    user = user_repo.authenticate_user(user_data.email, user_data.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    access_token = create_access_token(data={"sub": user.id, "email": user.email})
    refresh_token = create_refresh_token(data={"sub": user.id})
    
    return Token(
        access_token=access_token,
        refresh_token=refresh_token
    )


@router.get("/me", response_model=UserWithProfile)
async def get_current_user_info(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    
    return UserWithProfile(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        phone=current_user.phone,
        is_active=current_user.is_active,
        created_at=current_user.created_at,
        profile_image=profile.profile_image if profile else None,
        bio=profile.bio if profile else None,
        location=profile.location if profile else None,
        verification_status=profile.verification_status.value if profile else "unverified",
        trust_level=profile.trust_level.value if profile else "new",
        trust_score=int(profile.trust_score) if profile else 0
    )


@router.post("/logout")
async def logout(current_user: User = Depends(get_current_user)):
    # In a real implementation, you might want to invalidate the token
    # For now, this is a placeholder
    return {"message": "Successfully logged out"}
