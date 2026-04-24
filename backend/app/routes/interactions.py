"""Interaction CRUD routes."""

import logging
from datetime import time as dt_time
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Interaction, HCP, Attendee, MaterialShared, SampleDistributed
from app.schemas import InteractionCreate, InteractionUpdate, InteractionResponse

logger = logging.getLogger(__name__)

# ✅ FIX: removed /api
router = APIRouter(prefix="/interactions", tags=["Interactions"])


def _parse_time(time_str: str | None) -> dt_time | None:
    """Convert 'HH:MM' string to a time object."""
    if not time_str:
        return None
    h, m = time_str.split(":")
    return dt_time(int(h), int(m))


def _format_interaction(interaction: Interaction) -> dict:
    """Convert ORM object to response dict."""
    return {
        "id": interaction.id,
        "hcp_id": interaction.hcp_id,
        "interaction_type": interaction.interaction_type,
        "date": interaction.date,
        "time": interaction.time.strftime("%H:%M") if interaction.time else None,
        "topics": interaction.topics,
        "sentiment": interaction.sentiment,
        "outcomes": interaction.outcomes,
        "follow_up_actions": interaction.follow_up_actions,
        "ai_summary": interaction.ai_summary,
        "created_at": str(interaction.created_at) if interaction.created_at else None,
        "updated_at": str(interaction.updated_at) if interaction.updated_at else None,
        "hcp": interaction.hcp,
        "attendees": [{"name": a.name} for a in interaction.attendees],
        "materials": [{"material_name": m.material_name} for m in interaction.materials],
        "samples": [{"sample_name": s.sample_name, "quantity": s.quantity} for s in interaction.samples],
    }


# -------------------------------
# LIST
# -------------------------------
@router.get("/", response_model=list[InteractionResponse])
def list_interactions(
    hcp_id: int | None = Query(default=None),
    limit: int = Query(default=50, le=200),
    db: Session = Depends(get_db),
):
    query = db.query(Interaction).options(
        joinedload(Interaction.hcp),
        joinedload(Interaction.attendees),
        joinedload(Interaction.materials),
        joinedload(Interaction.samples),
    )

    if hcp_id:
        query = query.filter(Interaction.hcp_id == hcp_id)

    interactions = query.order_by(Interaction.date.desc()).limit(limit).all()
    return [_format_interaction(i) for i in interactions]


# -------------------------------
# GET ONE
# -------------------------------
@router.get("/{interaction_id}", response_model=InteractionResponse)
def get_interaction(interaction_id: int, db: Session = Depends(get_db)):
    interaction = (
        db.query(Interaction)
        .options(
            joinedload(Interaction.hcp),
            joinedload(Interaction.attendees),
            joinedload(Interaction.materials),
            joinedload(Interaction.samples),
        )
        .filter(Interaction.id == interaction_id)
        .first()
    )

    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    return _format_interaction(interaction)


# -------------------------------
# CREATE
# -------------------------------
@router.post("/", response_model=InteractionResponse, status_code=201)
def create_interaction(data: InteractionCreate, db: Session = Depends(get_db)):
    hcp = db.query(HCP).filter(HCP.id == data.hcp_id).first()
    if not hcp:
        raise HTTPException(status_code=400, detail="HCP not found")

    interaction = Interaction(
        hcp_id=data.hcp_id,
        interaction_type=data.interaction_type.value,
        date=data.date,
        time=_parse_time(data.time),
        topics=data.topics,
        sentiment=data.sentiment.value,
        outcomes=data.outcomes,
        follow_up_actions=data.follow_up_actions,
    )

    db.add(interaction)
    db.flush()

    for att in data.attendees:
        db.add(Attendee(interaction_id=interaction.id, name=att.name))

    for mat in data.materials:
        db.add(MaterialShared(interaction_id=interaction.id, material_name=mat.material_name))

    for smp in data.samples:
        db.add(SampleDistributed(
            interaction_id=interaction.id,
            sample_name=smp.sample_name,
            quantity=smp.quantity,
        ))

    db.commit()
    db.refresh(interaction)

    logger.info("Created interaction id=%d", interaction.id)

    return _format_interaction(interaction)


# -------------------------------
# UPDATE
# -------------------------------
@router.put("/{interaction_id}", response_model=InteractionResponse)
def update_interaction(interaction_id: int, data: InteractionUpdate, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()

    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    for field, value in data.dict(exclude_unset=True).items():
        if field == "time":
            setattr(interaction, field, _parse_time(value))
        elif field in ["interaction_type", "sentiment"] and value is not None:
            setattr(interaction, field, value.value)
        else:
            setattr(interaction, field, value)

    db.commit()
    db.refresh(interaction)

    logger.info("Updated interaction id=%d", interaction_id)

    return _format_interaction(interaction)


# -------------------------------
# DELETE
# -------------------------------
@router.delete("/{interaction_id}")
def delete_interaction(interaction_id: int, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()

    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    db.delete(interaction)
    db.commit()

    logger.info("Deleted interaction id=%d", interaction_id)

    return {"message": "Interaction deleted"}