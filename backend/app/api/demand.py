from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.demand import DemandAlert
from app.models.need import NeedRequest
from app.schemas.demand import DemandAlertCreate, DemandAlertResponse
from datetime import datetime, timedelta
import uuid

router = APIRouter(prefix="/api/demand-alerts", tags=["demand-alerts"])


@router.post("/", response_model=DemandAlertResponse)
async def create_demand_alert(
    demand_data: DemandAlertCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Verify the need request belongs to the user
    need = db.query(NeedRequest).filter(
        NeedRequest.id == demand_data.need_request_id,
        NeedRequest.user_id == current_user.id
    ).first()
    
    if not need:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Need request not found"
        )
    
    # Check if demand alert already exists
    existing = db.query(DemandAlert).filter(
        DemandAlert.need_request_id == demand_data.need_request_id
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Demand alert already exists for this need"
        )
    
    # Create demand alert
    alert_id = str(uuid.uuid4())
    expires_at = datetime.utcnow() + timedelta(days=7)  # Expire in 7 days
    
    alert = DemandAlert(
        id=alert_id,
        need_request_id=demand_data.need_request_id,
        category=demand_data.category,
        location=demand_data.location,
        radius_km=demand_data.radius_km,
        status="active",
        expires_at=expires_at
    )
    
    db.add(alert)
    db.commit()
    db.refresh(alert)
    
    return DemandAlertResponse(
        id=alert.id,
        need_request_id=alert.need_request_id,
        category=alert.category,
        location=alert.location,
        radius_km=alert.radius_km,
        status=alert.status.value,
        created_at=alert.created_at,
        expires_at=alert.expires_at
    )


@router.get("/", response_model=list[DemandAlertResponse])
async def get_my_demand_alerts(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Get demand alerts for user's needs
    alerts = db.query(DemandAlert).join(NeedRequest).filter(
        NeedRequest.user_id == current_user.id
    ).order_by(DemandAlert.created_at.desc()).all()
    
    return [
        DemandAlertResponse(
            id=alert.id,
            need_request_id=alert.need_request_id,
            category=alert.category,
            location=alert.location,
            radius_km=alert.radius_km,
            status=alert.status.value,
            created_at=alert.created_at,
            expires_at=alert.expires_at
        )
        for alert in alerts
    ]


@router.get("/owner-alerts", response_model=list[DemandAlertResponse])
async def get_alerts_for_my_assets(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get demand alerts that might match the owner's assets"""
    # Get owner's asset categories
    from app.models.asset import Asset
    owner_assets = db.query(Asset).filter(
        Asset.owner_id == current_user.id,
        Asset.is_active == True
    ).all()
    
    if not owner_assets:
        return []
    
    owner_categories = set(asset.category for asset in owner_assets)
    owner_locations = set(asset.location for asset in owner_assets)
    
    # Find active demand alerts matching owner's categories/locations
    alerts = db.query(DemandAlert).filter(
        DemandAlert.status == "active",
        DemandAlert.expires_at > datetime.utcnow()
    ).all()
    
    matching_alerts = []
    for alert in alerts:
        # Check if category matches
        if alert.category in owner_categories:
            matching_alerts.append(alert)
        # Check if location is within radius (simplified)
        elif any(alert.location.lower() in loc.lower() for loc in owner_locations):
            matching_alerts.append(alert)
    
    return [
        DemandAlertResponse(
            id=alert.id,
            need_request_id=alert.need_request_id,
            category=alert.category,
            location=alert.location,
            radius_km=alert.radius_km,
            status=alert.status.value,
            created_at=alert.created_at,
            expires_at=alert.expires_at
        )
        for alert in matching_alerts
    ]


@router.get("/{alert_id}", response_model=DemandAlertResponse)
async def get_demand_alert(
    alert_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    alert = db.query(DemandAlert).filter(DemandAlert.id == alert_id).first()
    
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Demand alert not found"
        )
    
    # Verify user has access (either owns the need or is an owner checking alerts)
    need = db.query(NeedRequest).filter(NeedRequest.id == alert.need_request_id).first()
    if need.user_id != current_user.id:
        # Check if user is an owner with matching assets
        from app.models.asset import Asset
        has_matching_asset = db.query(Asset).filter(
            Asset.owner_id == current_user.id,
            Asset.category == alert.category
        ).first()
        
        if not has_matching_asset:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied"
            )
    
    return DemandAlertResponse(
        id=alert.id,
        need_request_id=alert.need_request_id,
        category=alert.category,
        location=alert.location,
        radius_km=alert.radius_km,
        status=alert.status.value,
        created_at=alert.created_at,
        expires_at=alert.expires_at
    )


@router.patch("/{alert_id}/fulfill")
async def fulfill_demand_alert(
    alert_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    alert = db.query(DemandAlert).filter(DemandAlert.id == alert_id).first()
    
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Demand alert not found"
        )
    
    need = db.query(NeedRequest).filter(NeedRequest.id == alert.need_request_id).first()
    if need.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the need requester can fulfill the alert"
        )
    
    alert.status = "fulfilled"
    db.commit()
    
    return {"message": "Demand alert fulfilled successfully"}
