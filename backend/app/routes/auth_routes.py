from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.database.orm_models import Farmer
from app.models.schemas import (
    AuthTokenResponse,
    FarmerLoginRequest,
    FarmerOut,
    FarmerRegisterRequest,
    FarmerUpdateRequest,
)
from app.services.auth_service import (
    create_access_token,
    get_current_farmer,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/api/auth", tags=["Authentication & Profile"])


@router.post("/register", response_model=AuthTokenResponse, status_code=status.HTTP_201_CREATED)
def register_farmer(payload: FarmerRegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(Farmer).filter(Farmer.phone == payload.phone.strip()).first()
    if existing:
        raise HTTPException(status_code=400, detail="A farmer account with this phone number already exists.")

    email_clean = payload.email.strip().lower() if payload.email and payload.email.strip() else None
    if email_clean:
        if db.query(Farmer).filter(Farmer.email == email_clean).first():
            raise HTTPException(status_code=400, detail="A farmer account with this email already exists.")

    farmer = Farmer(
        full_name=payload.full_name.strip(),
        phone=payload.phone.strip(),
        email=email_clean,
        password_hash=hash_password(payload.password),
        district=payload.district.strip(),
        village=(payload.village or "").strip(),
        farm_size_acres=payload.farm_size_acres,
        preferred_language=payload.preferred_language,
    )
    db.add(farmer)
    db.commit()
    db.refresh(farmer)

    token = create_access_token(farmer.id)
    return AuthTokenResponse(access_token=token, farmer=FarmerOut.model_validate(farmer))


@router.post("/login", response_model=AuthTokenResponse)
def login_farmer(payload: FarmerLoginRequest, db: Session = Depends(get_db)):
    ident = payload.identifier.strip()
    farmer = (
        db.query(Farmer)
        .filter(or_(Farmer.phone == ident, Farmer.email == ident.lower()))
        .first()
    )
    if not farmer or not verify_password(payload.password, farmer.password_hash):
        raise HTTPException(status_code=401, detail="Invalid phone/email or password.")

    token = create_access_token(farmer.id)
    return AuthTokenResponse(access_token=token, farmer=FarmerOut.model_validate(farmer))


@router.get("/me", response_model=FarmerOut)
def get_profile(farmer: Farmer = Depends(get_current_farmer)):
    return FarmerOut.model_validate(farmer)


@router.put("/me", response_model=FarmerOut)
def update_profile(
    payload: FarmerUpdateRequest,
    farmer: Farmer = Depends(get_current_farmer),
    db: Session = Depends(get_db),
):
    update_data = payload.model_dump(exclude_unset=True)
    if "email" in update_data and update_data["email"]:
        email_clean = update_data["email"].strip().lower()
        clash = db.query(Farmer).filter(Farmer.email == email_clean, Farmer.id != farmer.id).first()
        if clash:
            raise HTTPException(status_code=400, detail="Email is already used by another account.")
        update_data["email"] = email_clean

    for field, value in update_data.items():
        setattr(farmer, field, value)

    db.commit()
    db.refresh(farmer)
    return FarmerOut.model_validate(farmer)
