from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.booking import Booking
from app.models.condition import ConditionReport, ConditionImage
from app.schemas.condition import ConditionReportCreate, ConditionReportResponse, ConditionComparison
from datetime import datetime
import uuid

router = APIRouter(prefix="/api/bookings", tags=["condition"])


@router.post("/{booking_id}/condition", response_model=ConditionReportResponse)
async def create_condition_report(
    booking_id: str,
    condition_data: ConditionReportCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create condition report (before or after)"""
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    # Verify user has access (owner or renter)
    if booking.renter_id != current_user.id and booking.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    # Validate condition type timing
    if condition_data.condition_type == "before" and booking.handover_confirmed_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Before condition report must be created before handover"
        )
    
    if condition_data.condition_type == "after" and not booking.return_confirmed_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="After condition report can only be created after return"
        )
    
    # Check if condition report already exists for this type
    existing = db.query(ConditionReport).filter(
        ConditionReport.booking_id == booking_id,
        ConditionReport.condition_type == condition_data.condition_type
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{condition_data.condition_type} condition report already exists"
        )
    
    # Create condition report
    report_id = str(uuid.uuid4())
    report = ConditionReport(
        id=report_id,
        booking_id=booking_id,
        condition_type=condition_data.condition_type,
        condition=condition_data.condition,
        notes=condition_data.notes,
        created_by=current_user.id
    )
    
    db.add(report)
    db.commit()
    db.refresh(report)
    
    # Add images
    for image_url in condition_data.image_urls:
        image = ConditionImage(
            id=str(uuid.uuid4()),
            condition_report_id=report_id,
            image_url=image_url
        )
        db.add(image)
    
    db.commit()
    
    return ConditionReportResponse(
        id=report.id,
        booking_id=report.booking_id,
        condition_type=report.condition_type.value,
        condition=report.condition,
        notes=report.notes,
        created_by=report.created_by,
        created_at=report.created_at,
        images=condition_data.image_urls
    )


@router.get("/{booking_id}/condition", response_model=list[ConditionReportResponse])
async def get_condition_reports(
    booking_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all condition reports for a booking"""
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
    
    reports = db.query(ConditionReport).filter(
        ConditionReport.booking_id == booking_id
    ).order_by(ConditionReport.created_at.asc()).all()
    
    result = []
    for report in reports:
        images = db.query(ConditionImage).filter(
            ConditionImage.condition_report_id == report.id
        ).all()
        
        result.append(ConditionReportResponse(
            id=report.id,
            booking_id=report.booking_id,
            condition_type=report.condition_type.value,
            condition=report.condition,
            notes=report.notes,
            created_by=report.created_by,
            created_at=report.created_at,
            images=[img.image_url for img in images]
        ))
    
    return result


@router.post("/{booking_id}/condition/compare", response_model=ConditionComparison)
async def compare_condition_reports(
    booking_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Compare before and after condition reports using AI-assisted analysis"""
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
    
    # Get both condition reports
    before_report = db.query(ConditionReport).filter(
        ConditionReport.booking_id == booking_id,
        ConditionReport.condition_type == "before"
    ).first()
    
    after_report = db.query(ConditionReport).filter(
        ConditionReport.booking_id == booking_id,
        ConditionReport.condition_type == "after"
    ).first()
    
    if not before_report or not after_report:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Both before and after condition reports must exist to compare"
        )
    
    # Simple rule-based comparison (in production, this would use AI image comparison)
    differences = []
    has_differences = False
    needs_review = False
    
    # Compare condition ratings
    condition_order = ["excellent", "good", "fair", "poor"]
    before_index = condition_order.index(before_report.condition)
    after_index = condition_order.index(after_report.condition)
    
    if after_index < before_index:
        # Condition improved
        differences.append(f"Condition improved from {before_report.condition} to {after_report.condition}")
    elif after_index > before_index:
        # Condition worsened
        differences.append(f"Condition changed from {before_report.condition} to {after_report.condition}")
        has_differences = True
        needs_review = True
    
    # Compare notes for discrepancies
    if before_report.notes and after_report.notes:
        if before_report.notes.lower() != after_report.notes.lower():
            differences.append("Notes differ between before and after reports")
            has_differences = True
    
    # Calculate confidence based on condition match
    confidence = 0.9 if not has_differences else 0.6
    
    return ConditionComparison(
        booking_id=booking_id,
        has_differences=has_differences,
        differences=differences,
        confidence=confidence,
        needs_review=needs_review
    )
