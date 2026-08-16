from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.offer import Offer
from app.models.demand import DemandAlert
from app.models.asset import Asset
from app.schemas.offer import OfferCreate, OfferResponse
import uuid

router = APIRouter(prefix="/api/offers", tags=["offers"])


@router.post("/", response_model=OfferResponse)
async def create_offer(
    offer_data: OfferCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Verify demand alert exists and is active
    demand_alert = db.query(DemandAlert).filter(
        DemandAlert.id == offer_data.demand_alert_id,
        DemandAlert.status == "active"
    ).first()
    
    if not demand_alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Demand alert not found or not active"
        )
    
    # Verify asset belongs to the owner
    asset = db.query(Asset).filter(
        Asset.id == offer_data.asset_id,
        Asset.owner_id == current_user.id
    ).first()
    
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found or you don't own it"
        )
    
    # Check if offer already exists
    existing = db.query(Offer).filter(
        Offer.demand_alert_id == offer_data.demand_alert_id,
        Offer.owner_id == current_user.id,
        Offer.asset_id == offer_data.asset_id
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already made an offer for this asset"
        )
    
    # Create offer
    offer_id = str(uuid.uuid4())
    offer = Offer(
        id=offer_id,
        demand_alert_id=offer_data.demand_alert_id,
        owner_id=current_user.id,
        asset_id=offer_data.asset_id,
        price=offer_data.price,
        availability_confirmed=offer_data.availability_confirmed,
        notes=offer_data.notes,
        status="pending"
    )
    
    db.add(offer)
    db.commit()
    db.refresh(offer)
    
    return OfferResponse(
        id=offer.id,
        demand_alert_id=offer.demand_alert_id,
        owner_id=offer.owner_id,
        asset_id=offer.asset_id,
        price=offer.price,
        availability_confirmed=offer.availability_confirmed,
        notes=offer.notes,
        status=offer.status.value,
        created_at=offer.created_at,
        asset_name=asset.name,
        owner_name=current_user.full_name
    )


@router.get("/", response_model=list[OfferResponse])
async def get_my_offers(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Get offers made by the user (as owner)
    offers = db.query(Offer).filter(
        Offer.owner_id == current_user.id
    ).order_by(Offer.created_at.desc()).all()
    
    result = []
    for offer in offers:
        asset = db.query(Asset).filter(Asset.id == offer.asset_id).first()
        result.append(OfferResponse(
            id=offer.id,
            demand_alert_id=offer.demand_alert_id,
            owner_id=offer.owner_id,
            asset_id=offer.asset_id,
            price=offer.price,
            availability_confirmed=offer.availability_confirmed,
            notes=offer.notes,
            status=offer.status.value,
            created_at=offer.created_at,
            asset_name=asset.name if asset else None,
            owner_name=current_user.full_name
        ))
    
    return result


@router.get("/received", response_model=list[OfferResponse])
async def get_received_offers(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Get offers received for the user's demand alerts
    from app.models.need import NeedRequest
    
    # Get user's need requests
    user_needs = db.query(NeedRequest).filter(
        NeedRequest.user_id == current_user.id
    ).all()
    
    need_ids = [need.id for need in user_needs]
    
    # Get demand alerts for user's needs
    demand_alerts = db.query(DemandAlert).filter(
        DemandAlert.need_request_id.in_(need_ids)
    ).all()
    
    alert_ids = [alert.id for alert in demand_alerts]
    
    # Get offers for these demand alerts
    offers = db.query(Offer).filter(
        Offer.demand_alert_id.in_(alert_ids)
    ).order_by(Offer.created_at.desc()).all()
    
    result = []
    for offer in offers:
        asset = db.query(Asset).filter(Asset.id == offer.asset_id).first()
        owner = db.query(User).filter(User.id == offer.owner_id).first()
        result.append(OfferResponse(
            id=offer.id,
            demand_alert_id=offer.demand_alert_id,
            owner_id=offer.owner_id,
            asset_id=offer.asset_id,
            price=offer.price,
            availability_confirmed=offer.availability_confirmed,
            notes=offer.notes,
            status=offer.status.value,
            created_at=offer.created_at,
            asset_name=asset.name if asset else None,
            owner_name=owner.full_name if owner else None
        ))
    
    return result


@router.patch("/{offer_id}/accept")
async def accept_offer(
    offer_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    offer = db.query(Offer).filter(Offer.id == offer_id).first()
    
    if not offer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Offer not found"
        )
    
    # Verify user owns the demand alert
    demand_alert = db.query(DemandAlert).filter(
        DemandAlert.id == offer.demand_alert_id
    ).first()
    
    from app.models.need import NeedRequest
    need = db.query(NeedRequest).filter(
        NeedRequest.id == demand_alert.need_request_id
    ).first()
    
    if need.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to accept this offer"
        )
    
    offer.status = "accepted"
    db.commit()
    
    return {"message": "Offer accepted successfully"}


@router.patch("/{offer_id}/reject")
async def reject_offer(
    offer_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    offer = db.query(Offer).filter(Offer.id == offer_id).first()
    
    if not offer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Offer not found"
        )
    
    # Verify user owns the demand alert
    demand_alert = db.query(DemandAlert).filter(
        DemandAlert.id == offer.demand_alert_id
    ).first()
    
    from app.models.need import NeedRequest
    need = db.query(NeedRequest).filter(
        NeedRequest.id == demand_alert.need_request_id
    ).first()
    
    if need.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to reject this offer"
        )
    
    offer.status = "rejected"
    db.commit()
    
    return {"message": "Offer rejected successfully"}
