from typing import Optional
from fastapi import APIRouter, Depends, Query

from app.database.orm_models import Farmer
from app.services.auth_service import get_current_farmer
from app.services.weather_service import fetch_district_weather

router = APIRouter(prefix="/api/weather", tags=["Weather & Crop Risk"])


@router.get("")
async def get_weather(
    district: Optional[str] = Query(default=None),
    farmer: Farmer = Depends(get_current_farmer),
):
    target_district = district or farmer.district or "Lucknow"
    return await fetch_district_weather(target_district)
