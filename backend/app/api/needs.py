from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.need import NeedRequest, NeedRequirement
from app.schemas.need import NeedCreate, NeedAnalyze, RequirementExtraction, AccessRecommendation, NeedResponse
from app.services.ai.ai_service import get_ai_service
from datetime import datetime, timedelta
import uuid

router = APIRouter(prefix="/api/needs", tags=["needs"])


@router.post("/analyze", response_model=RequirementExtraction)
async def analyze_need(need_data: NeedAnalyze):
    ai_service = get_ai_service()
    requirements = await ai_service.extract_requirements(need_data.text)
    return RequirementExtraction(**requirements)


@router.post("/recommend", response_model=AccessRecommendation)
async def recommend_access(requirements: RequirementExtraction):
    ai_service = get_ai_service()
    method = await ai_service.recommend_access_method(requirements.dict())
    
    reasons = {
        "rent": "Short-term usage makes renting cost-effective",
        "borrow": "No rental cost available from trusted community",
        "buy": "Long-term usage makes purchasing more economical",
        "hire": "Service-based requirement better suited for hiring"
    }
    
    return AccessRecommendation(
        method=method,
        reason=reasons.get(method, "Based on your requirements"),
        confidence=0.85
    )


@router.post("/", response_model=NeedResponse)
async def create_need(
    need_data: NeedCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Get AI recommendation
    ai_service = get_ai_service()
    requirements = await ai_service.extract_requirements(need_data.original_text)
    access_method = await ai_service.recommend_access_method(requirements)
    
    # Create need request
    need_id = str(uuid.uuid4())
    need = NeedRequest(
        id=need_id,
        user_id=current_user.id,
        original_text=need_data.original_text,
        item=requirements.get("item", "unknown"),
        category=requirements.get("category") or need_data.category,
        date=need_data.date,
        start_time=need_data.start_time,
        end_time=need_data.end_time,
        duration_hours=requirements.get("duration_hours"),
        budget=requirements.get("budget") or need_data.budget,
        location=requirements.get("location") or need_data.location,
        radius_km=requirements.get("radius_km") or need_data.radius_km,
        purpose=requirements.get("purpose"),
        access_method=access_method,
        status="active"
    )
    
    db.add(need)
    db.commit()
    db.refresh(need)
    
    # Create requirements as structured data
    for key, value in requirements.items():
        if value:
            req = NeedRequirement(
                id=str(uuid.uuid4()),
                need_request_id=need_id,
                key=key,
                value=str(value)
            )
            db.add(req)
    
    db.commit()
    
    return NeedResponse(
        id=need.id,
        user_id=need.user_id,
        original_text=need.original_text,
        item=need.item,
        category=need.category,
        date=need.date,
        start_time=need.start_time,
        end_time=need.end_time,
        duration_hours=need.duration_hours,
        budget=need.budget,
        location=need.location,
        radius_km=need.radius_km,
        purpose=need.purpose,
        access_method=need.access_method.value,
        status=need.status.value,
        created_at=need.created_at
    )


@router.get("/", response_model=list[NeedResponse])
async def get_my_needs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    needs = db.query(NeedRequest).filter(
        NeedRequest.user_id == current_user.id
    ).order_by(NeedRequest.created_at.desc()).all()
    
    return [
        NeedResponse(
            id=need.id,
            user_id=need.user_id,
            original_text=need.original_text,
            item=need.item,
            category=need.category,
            date=need.date,
            start_time=need.start_time,
            end_time=need.end_time,
            duration_hours=need.duration_hours,
            budget=need.budget,
            location=need.location,
            radius_km=need.radius_km,
            purpose=need.purpose,
            access_method=need.access_method.value,
            status=need.status.value,
            created_at=need.created_at
        )
        for need in needs
    ]


@router.get("/{need_id}", response_model=NeedResponse)
async def get_need(
    need_id: str,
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
    
    return NeedResponse(
        id=need.id,
        user_id=need.user_id,
        original_text=need.original_text,
        item=need.item,
        category=need.category,
        date=need.date,
        start_time=need.start_time,
        end_time=need.end_time,
        duration_hours=need.duration_hours,
        budget=need.budget,
        location=need.location,
        radius_km=need.radius_km,
        purpose=need.purpose,
        access_method=need.access_method.value,
        status=need.status.value,
        created_at=need.created_at
    )
