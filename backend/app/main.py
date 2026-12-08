from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.database.db import SessionLocal, init_db
from app.database.seed import seed_demo_data
from app.routes import (
    assistant_routes,
    auth_routes,
    crops_routes,
    dashboard_routes,
    disease_routes,
    mandi_routes,
    soil_routes,
    weather_routes,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    init_db()
    db = SessionLocal()
    try:
        seed_demo_data(db)
    finally:
        db.close()
    yield


settings = get_settings()

app = FastAPI(
    title="KisanMitra AI API",
    version=settings.app_version,
    description="AI-Powered Smart Farming Platform for Small & Marginal Farmers in Uttar Pradesh, India.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials="*" not in settings.cors_origin_list,
    allow_methods=["*"],
    allow_headers=["*"],
)

upload_path = Path(settings.upload_dir)
upload_path.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(upload_path)), name="uploads")

app.include_router(auth_routes.router)
app.include_router(dashboard_routes.router)
app.include_router(crops_routes.router)
app.include_router(disease_routes.router)
app.include_router(weather_routes.router)
app.include_router(mandi_routes.router)
app.include_router(soil_routes.router)
app.include_router(assistant_routes.router)


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "KisanMitra AI Backend"}
