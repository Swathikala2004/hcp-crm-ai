"""
Pydantic schemas for request/response validation.
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import date
from enum import Enum


# ============================
# Enums
# ============================

class SentimentEnum(str, Enum):
    positive = "positive"
    neutral = "neutral"
    negative = "negative"


class InteractionTypeEnum(str, Enum):
    meeting = "meeting"
    call = "call"
    email = "email"
    conference = "conference"
    lunch = "lunch"
    other = "other"


# ============================
# HCP Schemas
# ============================

class HCPCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    specialty: Optional[str] = None
    institution: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None


class HCPResponse(BaseModel):
    id: int
    name: str
    specialty: Optional[str]
    institution: Optional[str]
    email: Optional[str]
    phone: Optional[str]

    model_config = {"from_attributes": True}


# ============================
# Attendee
# ============================

class AttendeeSchema(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)


# ============================
# Material
# ============================

class MaterialSchema(BaseModel):
    material_name: str = Field(..., min_length=1, max_length=300)


# ============================
# Sample
# ============================

class SampleSchema(BaseModel):
    sample_name: str = Field(..., min_length=1, max_length=300)
    quantity: int = Field(default=1, ge=1)


# ============================
# Interaction Schemas
# ============================

class InteractionCreate(BaseModel):
    hcp_id: int
    interaction_type: InteractionTypeEnum = InteractionTypeEnum.meeting
    date: date
    time: Optional[str] = None
    topics: Optional[str] = None
    sentiment: SentimentEnum = SentimentEnum.neutral
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None

    # 🔥 FIXED
    attendees: List[AttendeeSchema] = Field(default_factory=list)
    materials: List[MaterialSchema] = Field(default_factory=list)
    samples: List[SampleSchema] = Field(default_factory=list)

    # ---------------------------
    # Validators
    # ---------------------------
    @field_validator("time")
    @classmethod
    def validate_time(cls, v):
        if v is None:
            return v

        parts = v.split(":")
        if len(parts) != 2:
            raise ValueError("Time must be HH:MM")

        try:
            h, m = int(parts[0]), int(parts[1])
            if not (0 <= h <= 23 and 0 <= m <= 59):
                raise ValueError()
        except ValueError:
            raise ValueError("Invalid time format")

        return v

    @field_validator("topics", "outcomes", "follow_up_actions")
    @classmethod
    def strip_text(cls, v):
        if v:
            v = v.strip()
            return v if v else None
        return v


class InteractionUpdate(BaseModel):
    interaction_type: Optional[InteractionTypeEnum] = None
    date: Optional[date] = None
    time: Optional[str] = None
    topics: Optional[str] = None
    sentiment: Optional[SentimentEnum] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None

    # 🔥 FIXED
    attendees: Optional[List[AttendeeSchema]] = None
    materials: Optional[List[MaterialSchema]] = None
    samples: Optional[List[SampleSchema]] = None


class InteractionResponse(BaseModel):
    id: int
    hcp_id: int
    interaction_type: str
    date: date
    time: Optional[str]
    topics: Optional[str]
    sentiment: str
    outcomes: Optional[str]
    follow_up_actions: Optional[str]
    ai_summary: Optional[str]
    created_at: Optional[str]
    updated_at: Optional[str]

    hcp: Optional[HCPResponse] = None

    # 🔥 FIXED
    attendees: List[AttendeeSchema] = Field(default_factory=list)
    materials: List[MaterialSchema] = Field(default_factory=list)
    samples: List[SampleSchema] = Field(default_factory=list)

    model_config = {"from_attributes": True}


# ============================
# 🔥 AI Interaction Schema (USED BY CHAT)
# ============================

class AIInteractionSchema(BaseModel):
    hcp_name: Optional[str] = None
    topics: Optional[str] = None
    sentiment: Optional[SentimentEnum] = None
    outcomes: Optional[str] = None
    follow_up_actions: Optional[str] = None


# ============================
# Chat Schemas
# ============================

class ChatMessage(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    interaction_id: Optional[int] = None


class ChatResponse(BaseModel):
    reply: str
    interaction: Optional[AIInteractionSchema] = None
    suggestions: List[str] = Field(default_factory=list)