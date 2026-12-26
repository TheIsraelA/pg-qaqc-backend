from pydantic import BaseModel


class KPI(BaseModel):
    key: str
    value: int
    change_pct: float


class DashboardSummary(BaseModel):
    range_days: int
    kpis: list[KPI]


class AuditTracker(BaseModel):
    completed: int
    in_progress: int
    overdue: int
    on_track_pct: float


class Series(BaseModel):
    name: str
    values: list[float | int]


class Trend(BaseModel):
    labels: list[str]
    series: list[Series]


class DCCOverview(BaseModel):
    compliance_pct: float
    documents_due: int


class WeldRepairRatio(BaseModel):
    ratio_pct: float
    target_pct: float


class UnreadCount(BaseModel):
    count: int
