from typing import Optional
from fastapi import APIRouter, Depends, Query

from app.database.orm_models import Farmer
from app.services.auth_service import get_current_farmer
from app.services.mandi_service import fetch_mandi_prices

router = APIRouter(prefix="/api/mandi", tags=["Smart Mandi"])


@router.get("")
async def get_mandi_prices(
    crop: Optional[str] = Query(default=None),
    district: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    farmer: Farmer = Depends(get_current_farmer),
):
    return await fetch_mandi_prices(crop=crop, district=district, search=search)
