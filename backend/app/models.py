"""Database models for the HCP CRM system."""
from datetime import datetime, date, time
from sqlalchemy import (
    Column, Integer, String, Text, Float, Date, Time,
    DateTime, ForeignKey, Enum
)
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class SentimentType(str, enum.Enum):
    positive = "positive"
    neutral = "neutral"
    negative = "negative"


class InteractionType(str, enum.Enum):
    meeting = "meeting"
    call = "call"
    email = "email"
    conference = "conference"
    lunch = "lunch"
    other = "other"


# --- HCP ---

class HCP(Base):
    __tablename__ = "hcps"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, index=True)
    specialty = Column(String(150), nullable=True)
    institution = Column(String(250), nullable=True)
    email = Column(String(200), nullable=True)
    phone = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    interactions = relationship("Interaction", back_populates="hcp")


# --- Interaction ---

class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_id = Column(Integer, ForeignKey("hcps.id"), nullable=False)
    interaction_type = Column(String(50), default="meeting")
    date = Column(Date, nullable=False)
    time = Column(Time, nullable=True)
    topics = Column(Text, nullable=True)
    sentiment = Column(String(20), default="neutral")
    outcomes = Column(Text, nullable=True)
    follow_up_actions = Column(Text, nullable=True)
    ai_summary = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    hcp = relationship("HCP", back_populates="interactions")
    attendees = relationship("Attendee", back_populates="interaction", cascade="all, delete-orphan")
    materials = relationship("MaterialShared", back_populates="interaction", cascade="all, delete-orphan")
    samples = relationship("SampleDistributed", back_populates="interaction", cascade="all, delete-orphan")


# --- Attendee ---

class Attendee(Base):
    __tablename__ = "attendees"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id"), nullable=False)
    name = Column(String(200), nullable=False)

    interaction = relationship("Interaction", back_populates="attendees")


# --- Materials Shared ---

class MaterialShared(Base):
    __tablename__ = "materials_shared"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id"), nullable=False)
    material_name = Column(String(300), nullable=False)

    interaction = relationship("Interaction", back_populates="materials")


# --- Samples Distributed ---

class SampleDistributed(Base):
    __tablename__ = "samples_distributed"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id"), nullable=False)
    sample_name = Column(String(300), nullable=False)
    quantity = Column(Integer, default=1)

    interaction = relationship("Interaction", back_populates="samples")
