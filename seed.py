#!/usr/bin/env python3
"""Seed the database with initial users and meeting types."""

import secrets
from datetime import datetime, timedelta
from app.database import SessionLocal, init_db
from app.models import User, MeetingType, Meeting

def seed_database():
    """Create initial users and meeting types."""
    init_db()
    db = SessionLocal()

    # Check if already seeded
    if db.query(User).count() > 0:
        print("Database already seeded!")
        db.close()
        return

    # Create users
    alex = User(
        name="Alex",
        phone="+15551234567",
        token=secrets.token_urlsafe(32)
    )
    jordan = User(
        name="Jordan",
        phone="+15559876543",
        token=secrets.token_urlsafe(32)
    )

    db.add(alex)
    db.add(jordan)
    db.commit()
    db.refresh(alex)
    db.refresh(jordan)

    print(f"✅ Created users:")
    print(f"  Alex: token={alex.token}")
    print(f"  Jordan: token={jordan.token}")

    # Create meeting types
    meeting_types = [
        MeetingType(
            name="Weekly Sync",
            category="general",
            frequency="weekly",
            day_of_week=2,  # Wednesday
            default_duration_min=60,
            template_items=["Week summary", "Any blockers?", "Next week prep"],
            is_active=True
        ),
        MeetingType(
            name="Monthly Finances",
            category="finances",
            frequency="monthly",
            day_of_month=1,
            default_duration_min=90,
            template_items=["Budget review", "Expenses", "Savings goals", "Upcoming bills"],
            is_active=True
        ),
        MeetingType(
            name="Monthly Life Review",
            category="life_areas",
            frequency="monthly",
            day_of_month=15,
            default_duration_min=120,
            template_items=["Career", "Health", "Relationships", "Growth", "Hobbies"],
            is_active=True
        ),
        MeetingType(
            name="Quarterly Planning",
            category="preparation",
            frequency="quarterly",
            month_of_year=1,
            day_of_month=1,
            default_duration_min=180,
            template_items=["Goals", "Projects", "Timeline", "Resources needed"],
            is_active=True
        ),
    ]

    for mt in meeting_types:
        db.add(mt)
    db.commit()

    print(f"\n✅ Created {len(meeting_types)} meeting types")

    # Create a few sample meetings
    now = datetime.utcnow()
    sample_meetings = [
        Meeting(
            title="Weekly Sync",
            meeting_type_id=meeting_types[0].id,
            scheduled_at=now + timedelta(days=2),
            duration_min=60,
            status="upcoming"
        ),
        Meeting(
            title="Monthly Finances Review",
            meeting_type_id=meeting_types[1].id,
            scheduled_at=now + timedelta(days=7),
            duration_min=90,
            status="upcoming"
        ),
    ]

    for meeting in sample_meetings:
        db.add(meeting)
    db.commit()

    print(f"✅ Created {len(sample_meetings)} sample meetings")

    db.close()
    print("\n✅ Database seeding complete!")

if __name__ == "__main__":
    seed_database()
