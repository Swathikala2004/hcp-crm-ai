"""Seed script — adds sample HCPs and interactions for testing."""
from datetime import date, time
from app.database import SessionLocal, init_db
from app.models import HCP, Interaction, Attendee, MaterialShared, SampleDistributed


def seed():
    init_db()
    db = SessionLocal()

    # Check if already seeded
    if db.query(HCP).count() > 0:
        print("Database already has data. Skipping seed.")
        db.close()
        return

    # Sample HCPs
    hcps = [
        HCP(name="Dr. Priya Sharma", specialty="Oncology", institution="Apollo Hospitals", email="priya.sharma@apollo.com"),
        HCP(name="Dr. Rajesh Patel", specialty="Cardiology", institution="Fortis Healthcare", email="rajesh.patel@fortis.com"),
        HCP(name="Dr. Ananya Gupta", specialty="Neurology", institution="AIIMS Delhi", email="ananya.gupta@aiims.edu"),
        HCP(name="Dr. James Wilson", specialty="Pulmonology", institution="Max Healthcare", email="james.w@maxhealth.com"),
        HCP(name="Dr. Sarah Chen", specialty="Dermatology", institution="Medanta", email="sarah.chen@medanta.org"),
    ]
    for hcp in hcps:
        db.add(hcp)
    db.flush()

    # Sample interactions
    ix1 = Interaction(
        hcp_id=hcps[0].id,
        interaction_type="meeting",
        date=date(2025, 4, 15),
        time=time(10, 30),
        topics="Discussed OncoBoost Phase III trial results and efficacy data",
        sentiment="positive",
        outcomes="Dr. Sharma interested in prescribing for eligible patients",
        follow_up_actions="Send Phase III PDF, schedule follow-up in 2 weeks",
    )
    db.add(ix1)
    db.flush()
    db.add(Attendee(interaction_id=ix1.id, name="Dr. Priya Sharma"))
    db.add(Attendee(interaction_id=ix1.id, name="Rep: Girish Chavidi"))
    db.add(MaterialShared(interaction_id=ix1.id, material_name="OncoBoost Phase III Brochure"))
    db.add(SampleDistributed(interaction_id=ix1.id, sample_name="OncoBoost 50mg", quantity=3))

    ix2 = Interaction(
        hcp_id=hcps[1].id,
        interaction_type="call",
        date=date(2025, 4, 12),
        time=time(14, 0),
        topics="Follow-up on CardioShield prescription feedback",
        sentiment="neutral",
        outcomes="Awaiting patient response data before next steps",
        follow_up_actions="Call back in 1 week for update",
    )
    db.add(ix2)

    ix3 = Interaction(
        hcp_id=hcps[2].id,
        interaction_type="conference",
        date=date(2025, 4, 10),
        topics="Met at NeuroScience 2025 conference, discussed NeuroCalm clinical data",
        sentiment="positive",
        outcomes="Dr. Gupta wants to be on advisory board",
        follow_up_actions="Add to advisory board invite list, send NeuroCalm data package",
    )
    db.add(ix3)

    db.commit()
    db.close()
    print("Database seeded with 5 HCPs and 3 sample interactions.")


if __name__ == "__main__":
    seed()
