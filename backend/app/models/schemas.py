from datetime import datetime
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field, field_validator


SupportedLanguage = Literal["en", "hi", "te"]
SupportedCrop = Literal["Tomato", "Potato", "Rice", "Cotton", "Chilli"]


class FarmerRegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    phone: str = Field(..., min_length=8, max_length=20)
    email: Optional[str] = Field(default=None, max_length=150)
    password: str = Field(..., min_length=6, max_length=128)
    district: str = Field(default="Lucknow", min_length=2, max_length=80)
    village: Optional[str] = Field(default="", max_length=120)
    farm_size_acres: float = Field(default=2.0, gt=0, le=500)
    preferred_language: SupportedLanguage = "en"


class FarmerLoginRequest(BaseModel):
    identifier: str = Field(..., min_length=3, max_length=150)  # phone or email
    password: str = Field(..., min_length=6, max_length=128)


class FarmerUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    email: Optional[str] = Field(default=None, max_length=150)
    district: Optional[str] = Field(default=None, min_length=2, max_length=80)
    village: Optional[str] = Field(default=None, max_length=120)
    farm_size_acres: Optional[float] = Field(default=None, gt=0, le=500)
    preferred_language: Optional[SupportedLanguage] = None
    unit_preference: Optional[Literal["acres", "bigha"]] = None
    voice_auto_read: Optional[bool] = None


class FarmerOut(BaseModel):
    id: int
    full_name: str
    phone: str
    email: Optional[str]
    district: str
    village: Optional[str]
    farm_size_acres: float
    preferred_language: str
    unit_preference: str
    voice_auto_read: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    farmer: FarmerOut


class CropCreateRequest(BaseModel):
    crop_name: str = Field(..., min_length=2, max_length=60)
    variety: Optional[str] = Field(default="", max_length=100)
    area_acres: float = Field(..., gt=0, le=500)
    sowing_date: str = Field(..., min_length=8, max_length=20)
    health_status: Literal["Healthy", "Watch", "Needs Attention", "Harvested"] = "Healthy"
    notes: Optional[str] = Field(default="", max_length=1000)


class CropUpdateRequest(BaseModel):
    crop_name: Optional[str] = Field(default=None, min_length=2, max_length=60)
    variety: Optional[str] = Field(default=None, max_length=100)
    area_acres: Optional[float] = Field(default=None, gt=0, le=500)
    sowing_date: Optional[str] = Field(default=None, min_length=8, max_length=20)
    health_status: Optional[Literal["Healthy", "Watch", "Needs Attention", "Harvested"]] = None
    notes: Optional[str] = Field(default=None, max_length=1000)


class CropOut(BaseModel):
    id: int
    farmer_id: int
    crop_name: str
    variety: Optional[str]
    area_acres: float
    sowing_date: str
    health_status: str
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ScanObservationUpdate(BaseModel):
    farmer_observation: str = Field(..., max_length=1000)


class ExpertConsultCreateRequest(BaseModel):
    scan_id: Optional[int] = None
    crop_type: str = Field(..., min_length=2, max_length=60)
    notes: Optional[str] = Field(default="", max_length=1000)


class ExpertConsultOut(BaseModel):
    id: int
    farmer_id: int
    scan_id: Optional[int]
    district: str
    crop_type: str
    notes: Optional[str]
    status: str
    helpline_number: str = "1800-180-1551"
    kvk_center: str = ""
    created_at: datetime


class DiseaseScanOut(BaseModel):
    id: int
    crop_type: str
    image_url: str
    predicted_disease: str
    confidence: float
    severity: str
    is_demo_mode: bool
    model_used: str
    low_confidence_warning: bool
    uncertainty_message: Optional[str]
    visible_symptoms: List[str]
    leaf_metrics: Dict[str, Any]
    prevention_methods: List[str]
    treatment_recommendations: List[str]
    expert_consult_recommended: bool
    farmer_observation: Optional[str]
    created_at: datetime


class SoilAdvisoryRequest(BaseModel):
    crop_type: str = Field(..., min_length=2, max_length=60)
    soil_type: str = Field(..., min_length=2, max_length=80)
    ph: Optional[float] = Field(default=None, ge=3.5, le=10.5)
    nitrogen_level: Optional[Literal["Low", "Medium", "High", "Unknown"]] = "Unknown"
    phosphorus_level: Optional[Literal["Low", "Medium", "High", "Unknown"]] = "Unknown"
    potassium_level: Optional[Literal["Low", "Medium", "High", "Unknown"]] = "Unknown"
    lab_tested: bool = False

    @field_validator("ph", mode="before")
    @classmethod
    def empty_str_to_none(cls, v):
        if v == "" or v is None:
            return None
        return float(v)


class AssistantChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    language: SupportedLanguage = "en"
    district: Optional[str] = None
