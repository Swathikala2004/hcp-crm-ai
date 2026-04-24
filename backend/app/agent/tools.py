"""
LangGraph agent tools for HCP interaction management.
"""

import logging
from datetime import date, datetime
from typing import Optional, List

from langchain_core.tools import tool
from sqlalchemy.orm import Session

from app.models import (
    HCP,
    Interaction,
    Attendee,
    MaterialShared,
    SampleDistributed,
)

logger = logging.getLogger(__name__)

# -------------------------------
# DB SESSION
# -------------------------------
_db_session: Optional[Session] = None


def set_db_session(db: Session):
    global _db_session
    _db_session = db


def get_db_session() -> Session:
    if _db_session is None:
        raise RuntimeError("DB session not set")
    return _db_session


# ===============================
# 🔥 TOOL 1: LOG INTERACTION
# ===============================
@tool
def log_interaction(
    hcp_name: str,
    interaction_type: str = "meeting",
    interaction_date: str = "",
    interaction_time: str = "",
    topics: str = "",
    sentiment: str = "neutral",
    outcomes: str = "",
    follow_up_actions: str = "",
    attendees: Optional[List[str]] = None,
    materials: Optional[List[str]] = None,
    samples: Optional[List[str]] = None,
) -> dict:
    """Log a complete HCP interaction with all fields."""

    db = get_db_session()

    attendees = attendees or []
    materials = materials or []
    samples = samples or []

    # HCP
    hcp = db.query(HCP).filter(HCP.name.ilike(f"%{hcp_name}%")).first()
    if not hcp:
        hcp = HCP(name=hcp_name.strip())
        db.add(hcp)
        db.flush()

    # Date
    try:
        parsed_date = (
            datetime.strptime(interaction_date, "%Y-%m-%d").date()
            if interaction_date else date.today()
        )
    except:
        parsed_date = date.today()

    # Time
    parsed_time = None
    if interaction_time:
        try:
            from datetime import time as dt_time
            h, m = map(int, interaction_time.split(":"))
            parsed_time = dt_time(h, m)
        except:
            parsed_time = None

    # Interaction
    interaction = Interaction(
        hcp_id=hcp.id,
        interaction_type=interaction_type,
        date=parsed_date,
        time=parsed_time,
        topics=topics,
        sentiment=sentiment,
        outcomes=outcomes,
        follow_up_actions=follow_up_actions,
    )

    db.add(interaction)
    db.flush()

    # Attendees
    for name in attendees:
        db.add(Attendee(interaction_id=interaction.id, name=name))

    # Materials
    for m in materials:
        db.add(MaterialShared(interaction_id=interaction.id, material_name=m))

    # Samples
    for s in samples:
        db.add(
            SampleDistributed(
                interaction_id=interaction.id,
                sample_name=s,
                quantity=1,
            )
        )

    db.commit()
    db.refresh(interaction)

    return {
        "status": "success",
        "message": f"Interaction logged with {hcp.name}",
        "interaction": {
            "id": interaction.id,
            "hcp_name": hcp.name,
            "topics": topics,
            "sentiment": sentiment,
            "attendees": attendees,
            "materials": materials,
            "samples": samples,
        },
    }


# ===============================
# 🔥 TOOL 2: EDIT INTERACTION
# ===============================
@tool
def edit_interaction(
    interaction_id: int,
    hcp_name: str = "",
    topics: str = "",
    sentiment: str = "",
    outcomes: str = "",
    follow_up_actions: str = "",
    attendees: Optional[List[str]] = None,
    materials: Optional[List[str]] = None,
    samples: Optional[List[str]] = None,
) -> dict:
    """Edit any field of an existing interaction."""

    db = get_db_session()

    attendees = attendees or []
    materials = materials or []
    samples = samples or []

    interaction = db.query(Interaction).filter(
        Interaction.id == interaction_id
    ).first()

    if not interaction:
        return {"status": "error", "message": "Interaction not found"}

    if topics:
        interaction.topics = topics

    if sentiment:
        interaction.sentiment = sentiment.lower()

    if outcomes:
        interaction.outcomes = outcomes

    if follow_up_actions:
        interaction.follow_up_actions = follow_up_actions

    if hcp_name:
        hcp = db.query(HCP).filter(HCP.name.ilike(f"%{hcp_name}%")).first()
        if not hcp:
            hcp = HCP(name=hcp_name)
            db.add(hcp)
            db.flush()
        interaction.hcp_id = hcp.id

    # Replace attendees
    if attendees:
        db.query(Attendee).filter(
            Attendee.interaction_id == interaction.id
        ).delete()
        for name in attendees:
            db.add(Attendee(interaction_id=interaction.id, name=name))

    # Replace materials
    if materials:
        db.query(MaterialShared).filter(
            MaterialShared.interaction_id == interaction.id
        ).delete()
        for m in materials:
            db.add(MaterialShared(interaction_id=interaction.id, material_name=m))

    # Replace samples
    if samples:
        db.query(SampleDistributed).filter(
            SampleDistributed.interaction_id == interaction.id
        ).delete()
        for s in samples:
            db.add(
                SampleDistributed(
                    interaction_id=interaction.id,
                    sample_name=s,
                    quantity=1,
                )
            )

    db.commit()

    return {
        "status": "success",
        "message": "Interaction updated successfully",
    }


# ===============================
# TOOL 3: SEARCH HCP
# ===============================
@tool
def search_hcp(query: str) -> str:
    """Search HCPs by name and return matching results."""
    db = get_db_session()
    results = db.query(HCP).filter(HCP.name.ilike(f"%{query}%")).all()

    if not results:
        return "No HCP found"

    return ", ".join([hcp.name for hcp in results])


# ===============================
# TOOL 4: HISTORY
# ===============================
@tool
def get_interaction_history(hcp_name: str) -> str:
    """Retrieve recent interaction history for a given HCP."""
    db = get_db_session()

    hcp = db.query(HCP).filter(HCP.name.ilike(f"%{hcp_name}%")).first()
    if not hcp:
        return "HCP not found"

    interactions = db.query(Interaction).filter(
        Interaction.hcp_id == hcp.id
    ).limit(5).all()

    return "\n".join([f"{i.date} - {i.topics}" for i in interactions])


# ===============================
# TOOL 5: FOLLOW-UP
# ===============================
@tool
def suggest_follow_ups(interaction_id: int) -> str:
    """Suggest follow-up actions for an interaction."""
    return "- Schedule follow-up meeting\n- Share clinical data\n- Send brochure"


# ===============================
# TOOL 6: SUMMARIZE
# ===============================
@tool
def summarize_topics(notes: str) -> str:
    """Summarize interaction notes into a concise summary."""
    return f"Summary: {notes}"


# ===============================
# EXPORT
# ===============================
ALL_TOOLS = [
    log_interaction,
    edit_interaction,
    search_hcp,
    get_interaction_history,
    suggest_follow_ups,
    summarize_topics,
]