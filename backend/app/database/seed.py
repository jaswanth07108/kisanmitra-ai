import json
from sqlalchemy.orm import Session

from app.database.orm_models import CropRecord, DiseaseScan, Farmer, SoilAssessment
from app.services.auth_service import hash_password


def seed_demo_data(db: Session) -> None:
    existing = db.query(Farmer).filter(Farmer.phone == "9876543210").first()
    if existing:
        return

    demo_farmer = Farmer(
        full_name="Rajesh Kumar Verma",
        phone="9876543210",
        email="rajesh.lucknow@kisanmitra.in",
        password_hash=hash_password("kisan123"),
        district="Lucknow",
        village="Kakori Block",
        farm_size_acres=2.5,
        preferred_language="en",
        unit_preference="acres",
        voice_auto_read=False,
    )
    db.add(demo_farmer)
    db.flush()

    crops = [
        CropRecord(
            farmer_id=demo_farmer.id,
            crop_name="Tomato",
            variety="Kashi Vishesh (H-86)",
            area_acres=0.8,
            sowing_date="2026-10-12",
            health_status="Watch",
            notes="Lower leaves checked after morning dew; mulched with paddy straw.",
        ),
        CropRecord(
            farmer_id=demo_farmer.id,
            crop_name="Potato",
            variety="Kufri Bahar",
            area_acres=1.0,
            sowing_date="2026-10-28",
            health_status="Healthy",
            notes="Earthing up completed; keeping watch on December fog humidity.",
        ),
        CropRecord(
            farmer_id=demo_farmer.id,
            crop_name="Chilli",
            variety="Kashi Anmol",
            area_acres=0.7,
            sowing_date="2026-09-20",
            health_status="Healthy",
            notes="Yellow sticky traps installed at 8 per acre.",
        ),
    ]
    db.add_all(crops)

    sample_scan = DiseaseScan(
        farmer_id=demo_farmer.id,
        crop_type="Tomato",
        image_path="",
        predicted_disease="Tomato Early Blight (Alternaria solani)",
        confidence=66.0,
        severity="Moderate",
        is_demo_mode=True,
        model_used="Development Demo Mode (OpenCV Symptom Heuristic — Sample Record)",
        low_confidence_warning=True,
        visible_symptoms_json=json.dumps([
            "Sample baseline record: Dark brown concentric rings on lower leaf.",
            "Yellowing halo surrounding necrotic leaf spots.",
        ]),
        leaf_metrics_json=json.dumps({
            "green_healthy_pct": 54.2,
            "yellow_chlorosis_pct": 14.8,
            "necrotic_spot_pct": 7.6,
            "detected_spot_clusters": 6,
        }),
        prevention_json=json.dumps([
            "Remove infected lower leaves early and avoid overhead irrigation.",
            "Apply straw mulch to reduce soil splash onto leaves.",
        ]),
        treatment_json=json.dumps([
            "Consult KVK Lucknow (ICAR-IISR Telibagh) before applying protective fungicide spray.",
        ]),
        expert_consult_recommended=True,
        farmer_observation="Noticed on 3 plants near field bund after light dew.",
    )
    db.add(sample_scan)

    sample_soil = SoilAssessment(
        farmer_id=demo_farmer.id,
        crop_type="Tomato",
        soil_type="Alluvial / Doab Loam",
        ph=7.4,
        nitrogen_level="Low",
        phosphorus_level="Medium",
        potassium_level="Medium",
        lab_tested=True,
        health_score=74,
        summary="Assessment for Tomato on Alluvial / Doab Loam based on Soil Health Card values.",
        recommendations_json=json.dumps({
            "lab_test_guidance": "Lab-tested values recorded. Re-test every 2-3 years.",
            "deficiency_explanations": ["Low Nitrogen (N): Causes pale yellow older leaves and weaker branching."],
            "fertilizer_management": ["Split Nitrogen application using Neem-coated Urea + Vermicompost."],
        }),
    )
    db.add(sample_soil)
    db.commit()
