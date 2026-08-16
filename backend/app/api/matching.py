from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.asset import Asset, AssetImage
from app.models.need import NeedRequest
from app.schemas.asset import AssetResponse
from typing import List
import math

router = APIRouter(prefix="/api/matching", tags=["matching"])


def calculate_match_score(requirements: dict, asset: Asset) -> float:
    """Calculate match score based on requirements and asset properties"""
    score = 0.0
    max_score = 100.0
    
    # Item/category match (40 points)
    if requirements.get("item", "").lower() in asset.name.lower():
        score += 40
    elif requirements.get("category") and requirements["category"].lower() == asset.category.lower():
        score += 30
    
    # Budget match (20 points)
    if requirements.get("budget"):
        if asset.rental_price <= requirements["budget"]:
            score += 20
        else:
            score += max(0, 20 - ((asset.rental_price - requirements["budget"]) / requirements["budget"]) * 20)
    
    # Location match (15 points)
    if requirements.get("location") and requirements["location"].lower() in asset.location.lower():
        score += 15
    
    # Availability match (15 points)
    if asset.available_for_rent:
        score += 15
    elif asset.available_for_borrow:
        score += 10
    
    # Condition bonus (10 points)
    if asset.condition.value in ["excellent", "good"]:
        score += 10
    elif asset.condition.value == "fair":
        score += 5
    
    return min(score, max_score)


@router.post("/search", response_model=List[AssetResponse])
async def search_matching_assets(
    need_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Get the need request
    need = db.query(NeedRequest).filter(
        NeedRequest.id == need_id,
        NeedRequest.user_id == current_user.id
    ).first()
    
    if not need:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Need not found"
        )
    
    # Build requirements dict
    requirements = {
        "item": need.item,
        "category": need.category,
        "budget": need.budget,
        "location": need.location,
        "radius_km": need.radius_km
    }
    
    # Get all active assets
    assets = db.query(Asset).filter(Asset.is_active == True).all()
    
    # Calculate match scores and filter
    matched_assets = []
    for asset in assets:
        # Skip own assets
        if asset.owner_id == current_user.id:
            continue
        
        score = calculate_match_score(requirements, asset)
        
        # Only include assets with reasonable match score (> 30)
        if score > 30:
            matched_assets.append((asset, score))
    
    # Sort by match score (descending)
    matched_assets.sort(key=lambda x: x[1], reverse=True)
    
    # Build response
    result = []
    for asset, score in matched_assets:
        images = db.query(AssetImage).filter(AssetImage.asset_id == asset.id).all()
        result.append(AssetResponse(
            id=asset.id,
            owner_id=asset.owner_id,
            name=asset.name,
            category=asset.category,
            description=asset.description,
            condition=asset.condition.value,
            rental_price=asset.rental_price,
            deposit=asset.deposit,
            available_for_rent=asset.available_for_rent,
            available_for_borrow=asset.available_for_borrow,
            location=asset.location,
            latitude=asset.latitude,
            longitude=asset.longitude,
            pickup_options=asset.pickup_options.split(",") if asset.pickup_options else [],
            delivery_available=asset.delivery_available,
            delivery_fee=asset.delivery_fee,
            rules=asset.rules,
            min_duration_hours=asset.min_duration_hours,
            max_duration_hours=asset.max_duration_hours,
            is_active=asset.is_active,
            created_at=asset.created_at,
            images=[img.image_url for img in images]
        ))
    
    return result


@router.get("/{need_id}/match-score")
async def get_match_score(
    need_id: str,
    asset_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    need = db.query(NeedRequest).filter(
        NeedRequest.id == need_id,
        NeedRequest.user_id == current_user.id
    ).first()
    
    if not need:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Need not found"
        )
    
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )
    
    requirements = {
        "item": need.item,
        "category": need.category,
        "budget": need.budget,
        "location": need.location,
        "radius_km": need.radius_km
    }
    
    score = calculate_match_score(requirements, asset)
    
    return {
        "need_id": need_id,
        "asset_id": asset_id,
        "match_score": score,
        "match_percentage": round(score, 2)
    }
