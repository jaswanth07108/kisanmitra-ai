from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.database.orm_models import CropRecord, Farmer
from app.models.schemas import CropCreateRequest, CropOut, CropUpdateRequest
from app.services.auth_service import get_current_farmer

router = APIRouter(prefix="/api/crops", tags=["My Crops"])


@router.get("", response_model=List[CropOut])
def list_crops(
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    crops = (
        db.query(CropRecord)
        .filter(CropRecord.farmer_id == farmer.id)
        .order_by(CropRecord.created_at.desc())
        .all()
    )
    return [CropOut.model_validate(c) for c in crops]


@router.post("", response_model=CropOut, status_code=201)
def create_crop(
    payload: CropCreateRequest,
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    crop = CropRecord(
        farmer_id=farmer.id,
        crop_name=payload.crop_name.strip(),
        variety=(payload.variety or "").strip(),
        area_acres=payload.area_acres,
        sowing_date=payload.sowing_date,
        health_status=payload.health_status,
        notes=(payload.notes or "").strip(),
    )
    db.add(crop)
    db.commit()
    db.refresh(crop)
    return CropOut.model_validate(crop)


@router.put("/{crop_id}", response_model=CropOut)
def update_crop(
    crop_id: int,
    payload: CropUpdateRequest,
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    crop = db.query(CropRecord).filter(CropRecord.id == crop_id, CropRecord.farmer_id == farmer.id).first()
    if not crop:
        raise HTTPException(status_code=404, detail="Crop record not found.")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(crop, field, value)

    db.commit()
    db.refresh(crop)
    return CropOut.model_validate(crop)


@router.delete("/{crop_id}", status_code=204)
def delete_crop(
    crop_id: int,
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    crop = db.query(CropRecord).filter(CropRecord.id == crop_id, CropRecord.farmer_id == farmer.id).first()
    if not crop:
        raise HTTPException(status_code=404, detail="Crop record not found.")
    db.delete(crop)
    db.commit()
