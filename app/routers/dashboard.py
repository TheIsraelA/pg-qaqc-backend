from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import require_role
from app.models import Role, User
from app.schemas.dashboard import (
    AuditTracker,
    DCCOverview,
    DashboardSummary,
    Trend,
    WeldRepairRatio,
)
from app.services import dashboard as service

router = APIRouter(prefix="/dashboard", tags=["dashboard"])
def validate_days(days: int) -> int:
    if days not in (7, 30, 90):
        raise HTTPException(status_code=422, detail="days must be one of 7, 30, or 90")
    return days


@router.get("/summary", response_model=DashboardSummary)
def get_summary(days: int = Query(7), _: User = Depends(require_role(Role.supervisor)), db: Session = Depends(get_db)):
    return service.summary(db, validate_days(days))


@router.get("/audit-tracker", response_model=AuditTracker)
def get_audit_tracker(_: User = Depends(require_role(Role.supervisor)), db: Session = Depends(get_db)):
    return service.audit_tracker(db)


@router.get("/nc-trend", response_model=Trend)
def get_nc_trend(days: int = Query(7), _: User = Depends(require_role(Role.supervisor)), db: Session = Depends(get_db)):
    return service.nc_trend(db, validate_days(days))


@router.get("/dcc-overview", response_model=DCCOverview)
def get_dcc_overview(_: User = Depends(require_role(Role.supervisor)), db: Session = Depends(get_db)):
    return service.dcc_overview(db)


@router.get("/customer-satisfaction", response_model=Trend)
def get_customer_satisfaction(days: int = Query(7), _: User = Depends(require_role(Role.supervisor)), db: Session = Depends(get_db)):
    return service.customer_satisfaction(db, validate_days(days))


@router.get("/weld-repair-ratio", response_model=WeldRepairRatio)
def get_weld_repair_ratio(days: int = Query(7), _: User = Depends(require_role(Role.supervisor)), db: Session = Depends(get_db)):
    return service.weld_repair_ratio(db, validate_days(days))
