"""Seed sample dashboard data for local development; never run automatically."""
from datetime import date, timedelta

from sqlalchemy import select

from app.db import SessionLocal
from app.models import (
    Audit, AuditStatus, ControlledDocument, CustomerSurvey, Finding,
    FindingSource, FindingStatus, Notification, Role, User, WeldRepair,
)

today = date.today()
with SessionLocal() as db:
    if db.scalar(select(Audit.id).limit(1)):
        print("skipped: dashboard sample data already exists")
        raise SystemExit(0)

    for offset in range(42, -1, -1):
        day = today - timedelta(days=offset)
        db.add(Audit(
            status=(AuditStatus.completed if offset % 4 == 0 else
                    AuditStatus.in_progress if offset % 4 == 1 else
                    AuditStatus.overdue if offset % 13 == 0 else AuditStatus.on_track),
            due_date=day,
            completed_date=day if offset % 4 == 0 else None,
        ))
        if offset % 2 == 0:
            db.add(Finding(
                source=FindingSource.internal if offset % 3 else FindingSource.external,
                status=FindingStatus.closed if offset % 5 == 0 else FindingStatus.open,
                created_date=day,
                closed_date=day if offset % 5 == 0 else None,
            ))
        db.add(CustomerSurvey(survey_date=day, score=3 + (offset % 3)))
        db.add(WeldRepair(repair_date=day, inspected_welds=80 + offset, repaired_welds=offset % 3))

    for offset in range(12):
        db.add(ControlledDocument(due_date=today + timedelta(days=offset - 3), compliant=offset % 5 != 0))
    supervisor = db.scalar(select(User).where(User.email == "supervisor@pivotgis.com", User.role == Role.supervisor))
    if supervisor:
        db.add(Notification(user_id=supervisor.id, is_read=False))
        db.add(Notification(user_id=supervisor.id, is_read=True))
    db.commit()
    print("created dashboard sample data")
