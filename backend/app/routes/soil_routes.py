import json
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.database.orm_models import Farmer, SoilAssessment
from app.models.schemas import SoilAdvisoryRequest
from app.services.auth_service import get_current_farmer
from app.services.soil_service import evaluate_soil_health

router = APIRouter(prefix="/api/soil", tags=["Soil & Crop Health Advisor"])


@router.post("/advise", status_code=201)
def advise_soil(
    payload: SoilAdvisoryRequest,
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    advice = evaluate_soil_health(payload)

    record = SoilAssessment(
        farmer_id=farmer.id,
        crop_type=payload.crop_type,
        soil_type=payload.soil_type,
        ph=payload.ph,
        nitrogen_level=payload.nitrogen_level,
        phosphorus_level=payload.phosphorus_level,
        potassium_level=payload.potassium_level,
        lab_tested=payload.lab_tested,
        health_score=advice["health_score"],
        summary=advice["summary"],
        recommendations_json=json.dumps({
            "lab_test_guidance": advice["lab_test_guidance"],
            "deficiency_explanations": advice["deficiency_explanations"],
            "fertilizer_management": advice["fertilizer_management"],
            "crop_rotation_suggestions": advice["crop_rotation_suggestions"],
            "soil_conservation": advice["soil_conservation"],
        }),
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return {"id": record.id, "created_at": record.created_at, **advice}


@router.get("/history")
def list_soil_history(
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(SoilAssessment)
        .filter(SoilAssessment.farmer_id == farmer.id)
        .order_by(SoilAssessment.created_at.desc())
        .limit(20)
        .all()
    )
    return [
        {
            "id": r.id,
            "crop_type": r.crop_type,
            "soil_type": r.soil_type,
            "ph": r.ph,
            "nitrogen_level": r.nitrogen_level,
            "phosphorus_level": r.phosphorus_level,
            "potassium_level": r.potassium_level,
            "lab_tested": r.lab_tested,
            "health_score": r.health_score,
            "summary": r.summary,
            "recommendations": json.loads(r.recommendations_json or "{}"),
            "created_at": r.created_at,
        }
        for r in rows
    ]
