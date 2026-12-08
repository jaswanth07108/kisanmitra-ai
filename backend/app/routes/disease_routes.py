import json
import uuid
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session

from app.ai.disease_detector import get_disease_detector
from app.config import get_settings
from app.database.db import get_db
from app.database.orm_models import DiseaseScan, ExpertConsultRequest, Farmer
from app.models.schemas import (
    DiseaseScanOut,
    ExpertConsultCreateRequest,
    ExpertConsultOut,
    ScanObservationUpdate,
)
from app.services.auth_service import get_current_farmer
from app.services.up_data import UP_DISTRICTS

router = APIRouter(prefix="/api/disease", tags=["AI Crop Disease Detection"])

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def _serialize_scan(scan: DiseaseScan) -> DiseaseScanOut:
    uncertainty_msg = None
    if scan.is_demo_mode:
        uncertainty_msg = (
            "Development / Demo Mode: OpenCV analyzed visual symptoms in this image, "
            "but exact crop & pathogen recognition requires GEMINI_API_KEY or a trained multi-crop model."
        )
    elif scan.low_confidence_warning:
        uncertainty_msg = (
            "Low Confidence Warning: Re-capture a sharp close-up photo in daylight or consult an agricultural expert."
        )

    image_url = f"/uploads/{Path(scan.image_path).name}" if scan.image_path else ""

    return DiseaseScanOut(
        id=scan.id,
        crop_type=scan.crop_type,
        image_url=image_url,
        predicted_disease=scan.predicted_disease,
        confidence=scan.confidence,
        severity=scan.severity,
        is_demo_mode=scan.is_demo_mode,
        model_used=scan.model_used,
        low_confidence_warning=scan.low_confidence_warning,
        uncertainty_message=uncertainty_msg,
        visible_symptoms=json.loads(scan.visible_symptoms_json or "[]"),
        leaf_metrics=json.loads(scan.leaf_metrics_json or "{}"),
        prevention_methods=json.loads(scan.prevention_json or "[]"),
        treatment_recommendations=json.loads(scan.treatment_json or "[]"),
        expert_consult_recommended=scan.expert_consult_recommended,
        farmer_observation=scan.farmer_observation,
        created_at=scan.created_at,
    )


@router.post("/analyze", response_model=DiseaseScanOut, status_code=201)
async def analyze_crop_leaf(
    crop_type: Optional[str] = Form(default="Auto"),
    notes: Optional[str] = Form(default=""),
    image: UploadFile = File(...),
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    raw_bytes = await image.read()
    if not raw_bytes or len(raw_bytes) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Please upload a valid image smaller than 10 MB.")

    detector = get_disease_detector()
    try:
        result = detector.analyze(
            image_bytes=raw_bytes,
            crop_type=(crop_type or "Auto").strip(),
            mime_type=image.content_type or "image/jpeg",
            notes=(notes or "").strip(),
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    settings = get_settings()
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    ext = Path(image.filename or "crop.jpg").suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        ext = ".jpg"
    filename = f"scan_{farmer.id}_{uuid.uuid4().hex[:10]}{ext}"
    saved_path = upload_dir / filename
    saved_path.write_bytes(raw_bytes)

    identified_crop = result.get("identified_crop") or (crop_type or "Detected Crop")

    scan = DiseaseScan(
        farmer_id=farmer.id,
        crop_type=str(identified_crop)[:60],
        image_path=str(saved_path),
        predicted_disease=result["predicted_disease"],
        confidence=result["confidence"],
        severity=result["severity"],
        is_demo_mode=result["is_demo_mode"],
        model_used=result["model_used"],
        low_confidence_warning=result["low_confidence_warning"],
        visible_symptoms_json=json.dumps(result["visible_symptoms"]),
        leaf_metrics_json=json.dumps(result["leaf_metrics"]),
        prevention_json=json.dumps(result["prevention_methods"]),
        treatment_json=json.dumps(result["treatment_recommendations"]),
        expert_consult_recommended=result["expert_consult_recommended"],
        farmer_observation=(notes or "").strip(),
    )
    db.add(scan)
    db.commit()
    db.refresh(scan)

    return _serialize_scan(scan)


@router.get("/history", response_model=List[DiseaseScanOut])
def get_scan_history(
    crop: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    query = db.query(DiseaseScan).filter(DiseaseScan.farmer_id == farmer.id)
    if crop and crop != "All":
        query = query.filter(DiseaseScan.crop_type.ilike(f"%{crop}%"))
    scans = query.order_by(DiseaseScan.created_at.desc()).all()
    if search:
        q = search.lower()
        scans = [
            s
            for s in scans
            if q in s.predicted_disease.lower()
            or q in s.crop_type.lower()
            or q in (s.farmer_observation or "").lower()
        ]
    return [_serialize_scan(s) for s in scans]


@router.patch("/history/{scan_id}", response_model=DiseaseScanOut)
def update_scan_observation(
    scan_id: int,
    payload: ScanObservationUpdate,
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    scan = db.query(DiseaseScan).filter(DiseaseScan.id == scan_id, DiseaseScan.farmer_id == farmer.id).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan record not found.")
    scan.farmer_observation = payload.farmer_observation.strip()
    db.commit()
    db.refresh(scan)
    return _serialize_scan(scan)


@router.delete("/history/{scan_id}", status_code=204)
def delete_scan(
    scan_id: int,
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    scan = db.query(DiseaseScan).filter(DiseaseScan.id == scan_id, DiseaseScan.farmer_id == farmer.id).first()
    if not scan:
        raise HTTPException(status_code=404, detail="Scan record not found.")
    db.delete(scan)
    db.commit()


@router.post("/consult", response_model=ExpertConsultOut, status_code=201)
def create_expert_consult(
    payload: ExpertConsultCreateRequest,
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    req = ExpertConsultRequest(
        farmer_id=farmer.id,
        scan_id=payload.scan_id,
        district=farmer.district,
        crop_type=payload.crop_type.strip(),
        notes=(payload.notes or "").strip(),
    )
    db.add(req)
    db.commit()
    db.refresh(req)

    kvk = UP_DISTRICTS.get(farmer.district, UP_DISTRICTS["Lucknow"])["kvk"]
    return ExpertConsultOut(
        id=req.id,
        farmer_id=req.farmer_id,
        scan_id=req.scan_id,
        district=req.district,
        crop_type=req.crop_type,
        notes=req.notes,
        status=req.status,
        kvk_center=kvk,
        created_at=req.created_at,
    )


@router.get("/consult", response_model=List[ExpertConsultOut])
def list_expert_consults(
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    reqs = (
        db.query(ExpertConsultRequest)
        .filter(ExpertConsultRequest.farmer_id == farmer.id)
        .order_by(ExpertConsultRequest.created_at.desc())
        .all()
    )
    kvk = UP_DISTRICTS.get(farmer.district, UP_DISTRICTS["Lucknow"])["kvk"]
    return [
        ExpertConsultOut(
            id=r.id,
            farmer_id=r.farmer_id,
            scan_id=r.scan_id,
            district=r.district,
            crop_type=r.crop_type,
            notes=r.notes,
            status=r.status,
            kvk_center=kvk,
            created_at=r.created_at,
        )
        for r in reqs
    ]
