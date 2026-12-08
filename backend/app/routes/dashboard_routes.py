from pathlib import Path
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.ai.disease_detector import get_disease_detector
from app.config import get_settings
from app.database.db import get_db
from app.database.orm_models import CropRecord, DiseaseScan, Farmer
from app.models.schemas import FarmerOut
from app.routes.disease_routes import _serialize_scan
from app.services.auth_service import get_current_farmer
from app.services.mandi_service import fetch_mandi_prices
from app.services.up_data import UP_DISTRICTS
from app.services.weather_service import fetch_district_weather

router = APIRouter(prefix="/api", tags=["Dashboard & System"])


@router.get("/districts")
def list_up_districts():
    return [
        {
            "name": d["name"],
            "hi_name": d["hi_name"],
            "agro_zone": d["agro_zone"],
            "kvk": d["kvk"],
            "major_mandis": d["major_mandis"],
        }
        for d in UP_DISTRICTS.values()
    ]


@router.get("/system/status")
def get_system_status():
    settings = get_settings()
    detector = get_disease_detector()
    return {
        "app": settings.app_name,
        "version": settings.app_version,
        "database_backend": "PostgreSQL" if settings.database_url.startswith("postgresql") else "SQLite (Local Persistent)",
        "disease_model_status": "trained_pytorch_mobilenetv2" if detector.trained_model_loaded else "development_demo_mode",
        "trained_weights_found": detector.trained_model_loaded,
        "model_weights_path": str(Path(settings.model_weights_path).name),
        "weather_api": "Open-Meteo Live API (No Key Required)",
        "mandi_api": "Live Agmarknet (data.gov.in)" if settings.data_gov_api_key else "Sample / Reference Mode (DATA_GOV_API_KEY not set)",
        "ai_assistant": f"Gemini Live ({settings.gemini_model})" if settings.gemini_api_key else "Guided Offline Advisory Mode (GEMINI_API_KEY not set)",
    }


@router.get("/dashboard/summary")
async def get_dashboard_summary(
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    crops = (
        db.query(CropRecord)
        .filter(CropRecord.farmer_id == farmer.id)
        .order_by(CropRecord.created_at.desc())
        .all()
    )
    scans = (
        db.query(DiseaseScan)
        .filter(DiseaseScan.farmer_id == farmer.id)
        .order_by(DiseaseScan.created_at.desc())
        .limit(5)
        .all()
    )

    weather = await fetch_district_weather(farmer.district)
    mandi = await fetch_mandi_prices(district=farmer.district)
    if not mandi["records"]:
        mandi = await fetch_mandi_prices()

    health_counts = {"Healthy": 0, "Watch": 0, "Needs Attention": 0, "Harvested": 0}
    for c in crops:
        health_counts[c.health_status] = health_counts.get(c.health_status, 0) + 1

    return {
        "farmer": FarmerOut.model_validate(farmer),
        "registered_crops": [
            {
                "id": c.id,
                "crop_name": c.crop_name,
                "variety": c.variety,
                "area_acres": c.area_acres,
                "sowing_date": c.sowing_date,
                "health_status": c.health_status,
            }
            for c in crops
        ],
        "crop_health_summary": [
            {"status": k, "count": v} for k, v in health_counts.items() if v > 0
        ]
        or [{"status": "Healthy", "count": 0}],
        "recent_scans": [_serialize_scan(s) for s in scans],
        "weather": weather,
        "mandi_highlights": {
            "is_sample_data": mandi["is_sample_data"],
            "source_label": mandi["source_label"],
            "records": mandi["records"][:4],
        },
        "alerts": weather.get("alerts", []),
    }
