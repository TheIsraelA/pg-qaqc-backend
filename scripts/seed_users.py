from datetime import datetime, timezone

from sqlalchemy import select

from app.core.security import hash_password
from app.db import SessionLocal
from app.models import Role, User

USERS = [
    ("supervisor@pivotgis.com", "Test Supervisor", Role.supervisor),
    ("member@pivotgis.com", "Test Member", Role.team_member),
]

with SessionLocal() as db:
    for email, full_name, role in USERS:
        exists = db.scalar(select(User).where(User.email == email))
        if exists:
            print(f"skipped (already exists): {email}")
            continue
        db.add(
            User(
                email=email,
                full_name=full_name,
                role=role,
                hashed_password=hash_password("ChangeMe123!"),
                is_active=True,
                created_at=datetime.now(timezone.utc),
            )
        )
        print(f"created: {email}")
    db.commit()
