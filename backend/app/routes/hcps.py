"""HCP (Healthcare Professional) routes."""

import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import HCP
from app.schemas import HCPCreate, HCPResponse

# -----------------------------------
# Logger
# -----------------------------------
logger = logging.getLogger(__name__)

# -----------------------------------
# Router (REMOVE /api)
# -----------------------------------
router = APIRouter(
    prefix="/hcps",
    tags=["HCPs"]
)

# -----------------------------------
# List HCPs
# -----------------------------------
@router.get("/", response_model=list[HCPResponse])
def list_hcps(
    search: str = Query(default="", max_length=100),
    db: Session = Depends(get_db),
):
    """List HCPs, optionally filtered by name search."""
    query = db.query(HCP)

    if search.strip():
        query = query.filter(HCP.name.ilike(f"%{search.strip()}%"))

    return query.order_by(HCP.name).limit(50).all()


# -----------------------------------
# Get Single HCP
# -----------------------------------
@router.get("/{hcp_id}", response_model=HCPResponse)
def get_hcp(hcp_id: int, db: Session = Depends(get_db)):
    """Get a single HCP by ID."""
    hcp = db.query(HCP).filter(HCP.id == hcp_id).first()

    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")

    return hcp


# -----------------------------------
# Create HCP
# -----------------------------------
@router.post("/", response_model=HCPResponse, status_code=201)
def create_hcp(data: HCPCreate, db: Session = Depends(get_db)):
    """Create a new HCP record."""
    hcp = HCP(
        name=data.name.strip(),
        specialty=data.specialty,
        institution=data.institution,
        email=data.email,
        phone=data.phone,
    )

    db.add(hcp)
    db.commit()
    db.refresh(hcp)

    logger.info("Created HCP id=%d name=%s", hcp.id, hcp.name)

    return hcp