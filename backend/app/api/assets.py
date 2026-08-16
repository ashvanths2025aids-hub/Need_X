from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.asset import Asset, AssetImage, AssetAvailability
from app.schemas.asset import AssetCreate, AssetResponse, AssetSearch, AssetImageCreate, AssetAvailabilityCreate
from typing import List
import uuid
import os
from app.core.config import settings

router = APIRouter(prefix="/api/assets", tags=["assets"])


@router.post("/", response_model=AssetResponse)
async def create_asset(
    asset_data: AssetCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    asset_id = str(uuid.uuid4())
    
    asset = Asset(
        id=asset_id,
        owner_id=current_user.id,
        name=asset_data.name,
        category=asset_data.category,
        description=asset_data.description,
        condition=asset_data.condition,
        rental_price=asset_data.rental_price,
        deposit=asset_data.deposit,
        available_for_rent=asset_data.available_for_rent,
        available_for_borrow=asset_data.available_for_borrow,
        location=asset_data.location,
        latitude=asset_data.latitude,
        longitude=asset_data.longitude,
        pickup_options=",".join(asset_data.pickup_options),
        delivery_available=asset_data.delivery_available,
        delivery_fee=asset_data.delivery_fee,
        rules=asset_data.rules,
        min_duration_hours=asset_data.min_duration_hours,
        max_duration_hours=asset_data.max_duration_hours
    )
    
    db.add(asset)
    db.commit()
    db.refresh(asset)
    
    return AssetResponse(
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
        images=[]
    )


@router.post("/{asset_id}/images", response_model=AssetResponse)
async def upload_asset_image(
    asset_id: str,
    file: UploadFile = File(...),
    is_primary: bool = False,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    asset = db.query(Asset).filter(
        Asset.id == asset_id,
        Asset.owner_id == current_user.id
    ).first()
    
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )
    
    # Create storage directory if it doesn't exist
    os.makedirs(settings.STORAGE_PATH, exist_ok=True)
    
    # Save file
    file_extension = file.filename.split(".")[-1]
    filename = f"{asset_id}_{uuid.uuid4()}.{file_extension}"
    file_path = os.path.join(settings.STORAGE_PATH, filename)
    
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    # If this is primary, remove primary from other images
    if is_primary:
        db.query(AssetImage).filter(
            AssetImage.asset_id == asset_id,
            AssetImage.is_primary == True
        ).update({"is_primary": False})
    
    # Create image record
    image = AssetImage(
        id=str(uuid.uuid4()),
        asset_id=asset_id,
        image_url=f"/storage/{filename}",
        is_primary=is_primary
    )
    
    db.add(image)
    db.commit()
    
    # Get all images
    images = db.query(AssetImage).filter(AssetImage.asset_id == asset_id).all()
    
    return AssetResponse(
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
    )


@router.get("/", response_model=List[AssetResponse])
async def search_assets(
    search: AssetSearch = None,
    db: Session = Depends(get_db)
):
    query = db.query(Asset).filter(Asset.is_active == True)
    
    if search:
        if search.category:
            query = query.filter(Asset.category == search.category)
        if search.location:
            query = query.filter(Asset.location.ilike(f"%{search.location}%"))
        if search.max_price:
            query = query.filter(Asset.rental_price <= search.max_price)
        if search.min_price:
            query = query.filter(Asset.rental_price >= search.min_price)
        if search.available_for_rent is not None:
            query = query.filter(Asset.available_for_rent == search.available_for_rent)
        if search.available_for_borrow is not None:
            query = query.filter(Asset.available_for_borrow == search.available_for_borrow)
        if search.condition:
            query = query.filter(Asset.condition == search.condition)
    
    assets = query.order_by(Asset.created_at.desc()).all()
    
    result = []
    for asset in assets:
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


@router.get("/my-assets", response_model=List[AssetResponse])
async def get_my_assets(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    assets = db.query(Asset).filter(
        Asset.owner_id == current_user.id
    ).order_by(Asset.created_at.desc()).all()
    
    result = []
    for asset in assets:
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


@router.get("/{asset_id}", response_model=AssetResponse)
async def get_asset(
    asset_id: str,
    db: Session = Depends(get_db)
):
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )
    
    images = db.query(AssetImage).filter(AssetImage.asset_id == asset_id).all()
    
    return AssetResponse(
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
    )


@router.post("/{asset_id}/availability")
async def add_availability(
    asset_id: str,
    availability_data: AssetAvailabilityCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    asset = db.query(Asset).filter(
        Asset.id == asset_id,
        Asset.owner_id == current_user.id
    ).first()
    
    if not asset:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Asset not found"
        )
    
    availability = AssetAvailability(
        id=str(uuid.uuid4()),
        asset_id=asset_id,
        start_date=availability_data.start_date,
        end_date=availability_data.end_date,
        is_available=availability_data.is_available
    )
    
    db.add(availability)
    db.commit()
    
    return {"message": "Availability added successfully"}
