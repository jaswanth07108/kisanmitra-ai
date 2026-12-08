import io
import os
import sys
from pathlib import Path

import cv2
import numpy as np
import pytest
from fastapi.testclient import TestClient

# Ensure backend root is importable
BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

os.environ["DATABASE_URL"] = f"sqlite:///{(BACKEND_DIR / 'test_kisanmitra.db').as_posix()}"

from app.main import app  # noqa: E402
from app.database.db import Base, engine  # noqa: E402


@pytest.fixture(scope="module")
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    test_db = BACKEND_DIR / "test_kisanmitra.db"
    if test_db.exists():
        test_db.unlink()


def _create_sample_leaf_png() -> bytes:
    img = np.zeros((224, 224, 3), dtype=np.uint8)
    # Green leaf background (BGR)
    img[:, :] = (40, 140, 40)
    # Add brown/yellow spots to simulate early blight lesions
    cv2.circle(img, (80, 90), 22, (20, 60, 110), -1)
    cv2.circle(img, (150, 130), 18, (25, 190, 210), -1)
    ok, buf = cv2.imencode(".png", img)
    assert ok
    return buf.tobytes()


def test_health_and_system_status(client: TestClient):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

    status_res = client.get("/api/system/status")
    assert status_res.status_code == 200
    body = status_res.json()
    assert "disease_model_status" in body
    assert body["trained_weights_found"] is False


def test_auth_crops_disease_soil_mandi_weather_assistant(client: TestClient):
    # 1. Register farmer
    reg_res = client.post(
        "/api/auth/register",
        json={
            "full_name": "Sunita Devi",
            "phone": "9988776655",
            "password": "password123",
            "district": "Varanasi",
            "village": "Pindra",
            "farm_size_acres": 1.8,
            "preferred_language": "hi",
        },
    )
    assert reg_res.status_code == 201
    token = reg_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Update profile
    me_res = client.put("/api/auth/me", json={"preferred_language": "en"}, headers=headers)
    assert me_res.status_code == 200
    assert me_res.json()["district"] == "Varanasi"

    # 3. Create, list, update, delete crop
    crop_res = client.post(
        "/api/crops",
        json={
            "crop_name": "Tomato",
            "variety": "Kashi Vishesh",
            "area_acres": 0.6,
            "sowing_date": "2026-10-15",
            "health_status": "Healthy",
            "notes": "Test plot",
        },
        headers=headers,
    )
    assert crop_res.status_code == 201
    crop_id = crop_res.json()["id"]

    list_crops = client.get("/api/crops", headers=headers)
    assert len(list_crops.json()) == 1

    # 4. Disease scan with any-crop OpenCV image bytes (no forced crop selection)
    leaf_bytes = _create_sample_leaf_png()
    scan_res = client.post(
        "/api/disease/analyze",
        files={"image": ("crop_sample.png", io.BytesIO(leaf_bytes), "image/png")},
        headers=headers,
    )
    assert scan_res.status_code == 201
    scan_data = scan_res.json()
    assert "Tomato" not in scan_data["crop_type"]
    assert scan_data["is_demo_mode"] is True
    assert scan_data["low_confidence_warning"] is True
    assert "leaf_metrics" in scan_data
    scan_id = scan_data["id"]

    # Also test a dark smut / kanki-like image
    smut_img = np.zeros((224, 224, 3), dtype=np.uint8)
    smut_img[:, :] = (30, 120, 90)
    cv2.rectangle(smut_img, (40, 40), (180, 180), (12, 12, 12), -1)
    _, smut_buf = cv2.imencode(".png", smut_img)
    smut_res = client.post(
        "/api/disease/analyze",
        data={"notes": "black kanki wheat ear"},
        files={"image": ("kanki.png", io.BytesIO(smut_buf.tobytes()), "image/png")},
        headers=headers,
    )
    assert smut_res.status_code == 201
    assert "Smut" in smut_res.json()["predicted_disease"] or "Kanki" in smut_res.json()["predicted_disease"]

    # Update scan observation & create KVK consult request
    obs_res = client.patch(
        f"/api/disease/history/{scan_id}",
        json={"farmer_observation": "Checked morning leaves"},
        headers=headers,
    )
    assert obs_res.status_code == 200
    assert obs_res.json()["farmer_observation"] == "Checked morning leaves"

    consult_res = client.post(
        "/api/disease/consult",
        json={"scan_id": scan_id, "crop_type": "Tomato", "notes": "Need KVK call"},
        headers=headers,
    )
    assert consult_res.status_code == 201
    assert "1800-180-1551" in consult_res.json()["helpline_number"]

    # 5. Soil advisory (without lab values -> should warn lab test needed)
    soil_res = client.post(
        "/api/soil/advise",
        json={
            "crop_type": "Tomato",
            "soil_type": "Alluvial / Doab Loam",
            "nitrogen_level": "Unknown",
            "phosphorus_level": "Unknown",
            "potassium_level": "Unknown",
            "lab_tested": False,
        },
        headers=headers,
    )
    assert soil_res.status_code == 201
    assert soil_res.json()["needs_lab_test"] is True

    # 6. Mandi endpoint
    mandi_res = client.get("/api/mandi?crop=Tomato", headers=headers)
    assert mandi_res.status_code == 200
    assert mandi_res.json()["is_sample_data"] is True
    assert len(mandi_res.json()["records"]) >= 1

    # 7. Multilingual AI assistant (EN / HI / TE)
    for lang, msg in [
        ("en", "Why are my tomato leaves turning yellow?"),
        ("hi", "टमाटर की पत्तियाँ पीली क्यों हो रही हैं?"),
        ("te", "టమాటా ఆకులు పసుపు రంగులోకి ఎందుకు మారుతున్నాయి?"),
    ]:
        chat_res = client.post(
            "/api/assistant/chat",
            json={"message": msg, "language": lang},
            headers=headers,
        )
        assert chat_res.status_code == 200
        assert len(chat_res.json()["message"]) > 20

    # Clean up crop
    del_res = client.delete(f"/api/crops/{crop_id}", headers=headers)
    assert del_res.status_code == 204
