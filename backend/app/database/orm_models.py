from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database.db import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Farmer(Base):
    __tablename__ = "farmers"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False)
    phone = Column(String(20), unique=True, index=True, nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=True)
    password_hash = Column(String(255), nullable=False)
    district = Column(String(80), nullable=False, default="Lucknow")
    village = Column(String(120), nullable=True, default="")
    farm_size_acres = Column(Float, nullable=False, default=2.0)
    preferred_language = Column(String(10), nullable=False, default="en")
    unit_preference = Column(String(20), nullable=False, default="acres")
    voice_auto_read = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)

    crops = relationship("CropRecord", back_populates="farmer", cascade="all, delete-orphan")
    scans = relationship("DiseaseScan", back_populates="farmer", cascade="all, delete-orphan")
    soil_assessments = relationship("SoilAssessment", back_populates="farmer", cascade="all, delete-orphan")
    chats = relationship("ChatMessage", back_populates="farmer", cascade="all, delete-orphan")
    consult_requests = relationship("ExpertConsultRequest", back_populates="farmer", cascade="all, delete-orphan")


class CropRecord(Base):
    __tablename__ = "crop_records"

    id = Column(Integer, primary_key=True, index=True)
    farmer_id = Column(Integer, ForeignKey("farmers.id", ondelete="CASCADE"), nullable=False, index=True)
    crop_name = Column(String(60), nullable=False)
    variety = Column(String(100), nullable=True, default="")
    area_acres = Column(Float, nullable=False, default=1.0)
    sowing_date = Column(String(20), nullable=False)
    health_status = Column(String(40), nullable=False, default="Healthy")
    notes = Column(Text, nullable=True, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    farmer = relationship("Farmer", back_populates="crops")


class DiseaseScan(Base):
    __tablename__ = "disease_scans"

    id = Column(Integer, primary_key=True, index=True)
    farmer_id = Column(Integer, ForeignKey("farmers.id", ondelete="CASCADE"), nullable=False, index=True)
    crop_type = Column(String(60), nullable=False)
    image_path = Column(String(255), nullable=False)
    predicted_disease = Column(String(150), nullable=False)
    confidence = Column(Float, nullable=False)
    severity = Column(String(40), nullable=False, default="Moderate")
    is_demo_mode = Column(Boolean, nullable=False, default=True)
    model_used = Column(String(120), nullable=False)
    low_confidence_warning = Column(Boolean, nullable=False, default=False)
    visible_symptoms_json = Column(Text, nullable=False, default="[]")
    leaf_metrics_json = Column(Text, nullable=False, default="{}")
    prevention_json = Column(Text, nullable=False, default="[]")
    treatment_json = Column(Text, nullable=False, default="[]")
    expert_consult_recommended = Column(Boolean, nullable=False, default=False)
    farmer_observation = Column(Text, nullable=True, default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    farmer = relationship("Farmer", back_populates="scans")


class SoilAssessment(Base):
    __tablename__ = "soil_assessments"

    id = Column(Integer, primary_key=True, index=True)
    farmer_id = Column(Integer, ForeignKey("farmers.id", ondelete="CASCADE"), nullable=False, index=True)
    crop_type = Column(String(60), nullable=False)
    soil_type = Column(String(80), nullable=False)
    ph = Column(Float, nullable=True)
    nitrogen_level = Column(String(40), nullable=True)
    phosphorus_level = Column(String(40), nullable=True)
    potassium_level = Column(String(40), nullable=True)
    lab_tested = Column(Boolean, nullable=False, default=False)
    health_score = Column(Integer, nullable=True)
    summary = Column(Text, nullable=False)
    recommendations_json = Column(Text, nullable=False, default="{}")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    farmer = relationship("Farmer", back_populates="soil_assessments")


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    farmer_id = Column(Integer, ForeignKey("farmers.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(20), nullable=False)  # 'user' or 'assistant'
    language = Column(String(10), nullable=False, default="en")
    message = Column(Text, nullable=False)
    ai_mode = Column(String(60), nullable=False, default="guided_offline")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    farmer = relationship("Farmer", back_populates="chats")


class ExpertConsultRequest(Base):
    __tablename__ = "expert_consult_requests"

    id = Column(Integer, primary_key=True, index=True)
    farmer_id = Column(Integer, ForeignKey("farmers.id", ondelete="CASCADE"), nullable=False, index=True)
    scan_id = Column(Integer, ForeignKey("disease_scans.id", ondelete="SET NULL"), nullable=True)
    district = Column(String(80), nullable=False)
    crop_type = Column(String(60), nullable=False)
    notes = Column(Text, nullable=True, default="")
    status = Column(String(40), nullable=False, default="Submitted to KVK Queue")
    created_at = Column(DateTime(timezone=True), default=utcnow)

    farmer = relationship("Farmer", back_populates="consult_requests")
