from datetime import date, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import (
    Audit,
    AuditStatus,
    ControlledDocument,
    CustomerSurvey,
    Finding,
    FindingSource,
    FindingStatus,
    Submission,
    SubmissionStatus,
    WeldRepair,
)


def _count(db: Session, model, *conditions) -> int:
    return int(db.scalar(select(func.count()).select_from(model).where(*conditions)) or 0)


def _change(current: int, previous: int) -> float:
    if previous == 0:
        return 100.0 if current else 0.0
    return round((current - previous) * 100 / previous, 1)


def summary(db: Session, days: int) -> dict:
    today = date.today()
    start = today - timedelta(days=days - 1)
    previous_start = start - timedelta(days=days)
    previous_end = start
    audit_current = _count(db, Audit, Audit.due_date >= start, Audit.due_date <= today)
    audit_previous = _count(db, Audit, Audit.due_date >= previous_start, Audit.due_date < previous_end)
    open_now = _count(db, Finding, Finding.status == FindingStatus.open, Finding.created_date >= start, Finding.created_date <= today)
    open_before = _count(db, Finding, Finding.status == FindingStatus.open, Finding.created_date >= previous_start, Finding.created_date < previous_end)
    closed_current = _count(db, Finding, Finding.status == FindingStatus.closed, Finding.closed_date >= start, Finding.closed_date <= today)
    closed_previous = _count(db, Finding, Finding.status == FindingStatus.closed, Finding.closed_date >= previous_start, Finding.closed_date < previous_end)
    actions_current = _count(db, Submission, Submission.created_at >= start, Submission.created_at < today + timedelta(days=1))
    actions_previous = _count(db, Submission, Submission.created_at >= previous_start, Submission.created_at < start)
    return {
        "range_days": days,
        "kpis": [
            {"key": "audits", "value": audit_current, "change_pct": _change(audit_current, audit_previous)},
            {"key": "open_findings", "value": open_now, "change_pct": _change(open_now, open_before)},
            {"key": "closed_findings", "value": closed_current, "change_pct": _change(closed_current, closed_previous)},
            {"key": "actions", "value": actions_current, "change_pct": _change(actions_current, actions_previous)},
        ],
    }


def audit_tracker(db: Session) -> dict:
    rows = db.execute(select(Audit.status, func.count(Audit.id)).group_by(Audit.status)).all()
    totals = {status: int(count) for status, count in rows}
    completed = totals.get(AuditStatus.completed, 0)
    in_progress = totals.get(AuditStatus.in_progress, 0)
    overdue = totals.get(AuditStatus.overdue, 0)
    total = sum(totals.values())
    on_track = totals.get(AuditStatus.on_track, 0)
    return {"completed": completed, "in_progress": in_progress, "overdue": overdue,
            "on_track_pct": round(on_track * 100 / total, 1) if total else 0}


def _daily_series(db: Session, model, date_col, metric, start: date, today: date, name: str) -> dict:
    day = func.date(date_col)
    rows = db.execute(
        select(day.label("day"), metric.label("value"))
        .where(date_col >= start, date_col <= today)
        .group_by(day)
        .order_by(day)
    ).all()
    labels = [row.day.isoformat() if hasattr(row.day, "isoformat") else str(row.day) for row in rows]
    values = [float(row.value) for row in rows]
    return {"labels": labels, "series": [{"name": name, "values": values}]}


def nc_trend(db: Session, days: int) -> dict:
    today = date.today()
    start = today - timedelta(days=days - 1)
    day = func.date(Finding.created_date)
    rows = db.execute(
        select(day.label("day"), Finding.source, func.count(Finding.id))
        .where(Finding.created_date >= start, Finding.created_date <= today)
        .group_by(day, Finding.source).order_by(day)
    ).all()
    day_key = lambda value: value.isoformat() if hasattr(value, "isoformat") else str(value)
    keys = sorted({day_key(row.day) for row in rows})
    values = {source: {key: 0 for key in keys} for source in FindingSource}
    for bucket, source, count in rows:
        values[source][day_key(bucket)] = int(count)
    return {"labels": keys, "series": [
        {"name": "Internal", "values": [values[FindingSource.internal][key] for key in keys]},
        {"name": "External", "values": [values[FindingSource.external][key] for key in keys]},
    ]}


def dcc_overview(db: Session) -> dict:
    total = int(db.scalar(select(func.count(ControlledDocument.id))) or 0)
    compliant = int(db.scalar(select(func.count(ControlledDocument.id)).where(ControlledDocument.compliant.is_(True))) or 0)
    due = _count(db, ControlledDocument, ControlledDocument.due_date <= date.today())
    return {"compliance_pct": round(compliant * 100 / total, 1) if total else 0, "documents_due": due}


def customer_satisfaction(db: Session, days: int) -> dict:
    today = date.today()
    start = today - timedelta(days=days - 1)
    return _daily_series(db, CustomerSurvey, CustomerSurvey.survey_date, func.avg(CustomerSurvey.score), start, today, "Average score")


def weld_repair_ratio(db: Session, days: int) -> dict:
    start = date.today() - timedelta(days=days - 1)
    repaired, inspected = db.execute(
        select(func.coalesce(func.sum(WeldRepair.repaired_welds), 0), func.coalesce(func.sum(WeldRepair.inspected_welds), 0))
        .where(WeldRepair.repair_date >= start, WeldRepair.repair_date <= date.today())
    ).one()
    return {"ratio_pct": round(float(repaired) * 100 / inspected, 1) if inspected else 0, "target_pct": 2.0}
