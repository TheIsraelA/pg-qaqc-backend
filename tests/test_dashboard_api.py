from datetime import date, datetime, timedelta, timezone
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db import get_db
from app.deps import get_current_user
from app.main import app
from app.models import (
    Audit, AuditStatus, Base, ControlledDocument, CustomerSurvey, Finding,
    FindingSource, FindingStatus, Notification, Role, User, WeldRepair,
)
from app.core.security import hash_password


@pytest.fixture()
def setup_api():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    from sqlalchemy import event

    @event.listens_for(engine, "connect")
    def sqlite_now(dbapi_connection, _):
        dbapi_connection.create_function("now", 0, lambda: datetime.now(timezone.utc).isoformat(" "))

    Base.metadata.create_all(engine)
    with Session(engine) as db:
        supervisor = User(email="supervisor@test.invalid", full_name="Supervisor", role=Role.supervisor, hashed_password=hash_password("password"), is_active=True)
        member = User(email="member@test.invalid", full_name="Member", role=Role.team_member, hashed_password=hash_password("password"), is_active=True)
        db.add_all([supervisor, member])
        db.flush()
        today = date.today()
        db.add_all([
            Audit(status=AuditStatus.completed, due_date=today, completed_date=today),
            Audit(status=AuditStatus.on_track, due_date=today),
            Finding(source=FindingSource.internal, status=FindingStatus.open, created_date=today),
            Finding(source=FindingSource.external, status=FindingStatus.closed, created_date=today, closed_date=today),
            ControlledDocument(due_date=today, compliant=True),
            ControlledDocument(due_date=today + timedelta(days=3), compliant=False),
            CustomerSurvey(survey_date=today, score=4),
            WeldRepair(repair_date=today, inspected_welds=100, repaired_welds=2),
            Notification(user_id=supervisor.id, is_read=False),
            Notification(user_id=supervisor.id, is_read=True),
            Notification(user_id=member.id, is_read=False),
        ])
        db.commit()
        supervisor_id, member_id = supervisor.id, member.id

    def db_override():
        with Session(engine) as db:
            yield db

    app.dependency_overrides[get_db] = db_override
    client = TestClient(app)

    def act_as(user_id):
        with Session(engine) as db:
            return db.get(User, user_id)

    yield client, supervisor_id, member_id, act_as
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.mark.parametrize("path", [
    "/api/v1/dashboard/summary", "/api/v1/dashboard/audit-tracker",
    "/api/v1/dashboard/nc-trend", "/api/v1/dashboard/dcc-overview",
    "/api/v1/dashboard/customer-satisfaction", "/api/v1/dashboard/weld-repair-ratio",
    "/api/v1/notifications/unread-count",
])
def test_all_new_endpoints_require_auth(setup_api, path):
    client, *_ = setup_api
    response = client.get(path)
    assert response.status_code == 401


def test_supervisor_dashboard_and_member_role_rules(setup_api):
    client, supervisor_id, member_id, act_as = setup_api
    app.dependency_overrides[get_current_user] = lambda: act_as(supervisor_id)
    expected = {
        "/api/v1/dashboard/summary?days=7": 200,
        "/api/v1/dashboard/audit-tracker": 200,
        "/api/v1/dashboard/nc-trend?days=7": 200,
        "/api/v1/dashboard/dcc-overview": 200,
        "/api/v1/dashboard/customer-satisfaction?days=7": 200,
        "/api/v1/dashboard/weld-repair-ratio?days=7": 200,
    }
    for path, status in expected.items():
        assert client.get(path).status_code == status

    summary = client.get("/api/v1/dashboard/summary?days=7").json()
    assert summary == {"range_days": 7, "kpis": [
        {"key": "audits", "value": 2, "change_pct": 100.0},
        {"key": "open_findings", "value": 1, "change_pct": 100.0},
        {"key": "closed_findings", "value": 1, "change_pct": 100.0},
        {"key": "actions", "value": 0, "change_pct": 0.0},
    ]}
    assert client.get("/api/v1/dashboard/audit-tracker").json() == {"completed": 1, "in_progress": 0, "overdue": 0, "on_track_pct": 50.0}
    assert client.get("/api/v1/dashboard/dcc-overview").json() == {"compliance_pct": 50.0, "documents_due": 1}
    assert client.get("/api/v1/dashboard/weld-repair-ratio?days=7").json() == {"ratio_pct": 2.0, "target_pct": 2.0}
    assert client.get("/api/v1/dashboard/nc-trend?days=7").json()["series"] == [
        {"name": "Internal", "values": [1]}, {"name": "External", "values": [1]},
    ]
    assert client.get("/api/v1/dashboard/customer-satisfaction?days=7").json()["series"][0]["values"] == [4.0]
    assert client.get("/api/v1/notifications/unread-count").json() == {"count": 1}

    app.dependency_overrides[get_current_user] = lambda: act_as(member_id)
    for path in (
        "/api/v1/dashboard/summary",
        "/api/v1/dashboard/audit-tracker",
        "/api/v1/dashboard/nc-trend",
        "/api/v1/dashboard/dcc-overview",
        "/api/v1/dashboard/customer-satisfaction",
        "/api/v1/dashboard/weld-repair-ratio",
    ):
        assert client.get(path).status_code == 403
    assert client.get("/api/v1/notifications/unread-count").json() == {"count": 1}


@pytest.mark.parametrize("endpoint", ["summary", "nc-trend", "customer-satisfaction", "weld-repair-ratio"])
@pytest.mark.parametrize("days", [1, 14, 365])
def test_days_accepts_only_7_30_90(setup_api, endpoint, days):
    client, supervisor_id, _, act_as = setup_api
    app.dependency_overrides[get_current_user] = lambda: act_as(supervisor_id)
    assert client.get(f"/api/v1/dashboard/{endpoint}?days={days}").status_code == 422


@pytest.mark.parametrize("days", [7, 30, 90])
def test_days_all_allowed_values(setup_api, days):
    client, supervisor_id, _, act_as = setup_api
    app.dependency_overrides[get_current_user] = lambda: act_as(supervisor_id)
    for endpoint in ("summary", "nc-trend", "customer-satisfaction", "weld-repair-ratio"):
        assert client.get(f"/api/v1/dashboard/{endpoint}?days={days}").status_code == 200
