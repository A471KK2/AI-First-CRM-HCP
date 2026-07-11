from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.models.crm import HCP, Interaction, Task


def seed_demo_data(db: Session) -> None:
    if db.query(HCP).count() > 0:
        return

    today = date.today()
    hcps = [
        HCP(
            name="Dr. Ananya Rao",
            specialty="Cardiology",
            organization="Lotus Heart Institute",
            city="Bengaluru",
            email="ananya.rao@example.com",
            phone="+91 98765 43210",
            priority="high",
            notes="Interested in digital adherence programs and patient education material.",
        ),
        HCP(
            name="Dr. Marcus Lee",
            specialty="Endocrinology",
            organization="Northside Medical Center",
            city="Mumbai",
            email="marcus.lee@example.com",
            phone="+91 99887 77665",
            priority="medium",
            notes="Prefers concise clinical evidence and quarterly follow-ups.",
        ),
        HCP(
            name="Dr. Priya Menon",
            specialty="Pulmonology",
            organization="ClearBreath Clinic",
            city="Delhi",
            email="priya.menon@example.com",
            phone="+91 91234 56789",
            priority="low",
            notes="Recently onboarded; needs introductory materials and care pathway overview.",
        ),
    ]
    db.add_all(hcps)
    db.flush()

    db.add_all(
        [
            Interaction(
                hcp_id=hcps[0].id,
                type="meeting",
                subject="Adherence program discussion",
                summary="Reviewed patient education gaps and agreed to share a digital adherence pilot outline.",
                occurred_on=today - timedelta(days=8),
                occurred_at="10:30",
                attendees="Dr. Ananya Rao, field team",
                materials_shared="Digital adherence pilot outline",
                sentiment="positive",
                outcomes="HCP requested pilot outline.",
                follow_up_actions="Send adherence pilot outline",
            ),
            Interaction(
                hcp_id=hcps[1].id,
                type="call",
                subject="Evidence update",
                summary="Requested a compact summary of latest outcomes data before next department review.",
                occurred_on=today - timedelta(days=15),
                occurred_at="15:00",
                attendees="Dr. Marcus Lee",
                materials_shared="Outcomes evidence summary",
                sentiment="neutral",
                outcomes="Needs evidence brief before review.",
                follow_up_actions="Prepare outcomes evidence brief",
            ),
            Interaction(
                hcp_id=hcps[2].id,
                type="email",
                subject="Introductory resources",
                summary="Sent onboarding packet and proposed a short follow-up meeting.",
                occurred_on=today - timedelta(days=4),
                occurred_at="09:15",
                materials_shared="Onboarding packet",
                sentiment="positive",
                outcomes="Introductory material shared.",
                follow_up_actions="Schedule follow-up meeting",
            ),
            Task(
                hcp_id=hcps[0].id,
                title="Send adherence pilot outline",
                due_date=today + timedelta(days=2),
                status="open",
            ),
            Task(
                hcp_id=hcps[1].id,
                title="Prepare outcomes evidence brief",
                due_date=today + timedelta(days=5),
                status="open",
            ),
        ]
    )
    db.commit()
