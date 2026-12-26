import enum
import uuid
from datetime import date

from sqlalchemy import Date, Enum, Index, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class FindingSource(str, enum.Enum):
    internal = "internal"
    external = "external"


class FindingStatus(str, enum.Enum):
    open = "open"
    closed = "closed"


class AuditStatus(str, enum.Enum):
    completed = "completed"
    in_progress = "in_progress"
    overdue = "overdue"
    on_track = "on_track"


class Audit(Base):
    __tablename__ = "audits"
    __table_args__ = (Index("ix_audits_status_due_date", "status", "due_date"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    status: Mapped[AuditStatus] = mapped_column(Enum(AuditStatus), index=True)
    due_date: Mapped[date] = mapped_column(Date, index=True)
    completed_date: Mapped[date | None] = mapped_column(Date, nullable=True)


class Finding(Base):
    __tablename__ = "findings"
    __table_args__ = (Index("ix_findings_created_status", "created_date", "status"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source: Mapped[FindingSource] = mapped_column(Enum(FindingSource), index=True)
    status: Mapped[FindingStatus] = mapped_column(Enum(FindingStatus), index=True)
    created_date: Mapped[date] = mapped_column(Date, index=True)
    closed_date: Mapped[date | None] = mapped_column(Date, nullable=True)


class ControlledDocument(Base):
    __tablename__ = "controlled_documents"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    due_date: Mapped[date] = mapped_column(Date, index=True)
    compliant: Mapped[bool] = mapped_column(default=True)


class CustomerSurvey(Base):
    __tablename__ = "customer_surveys"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    survey_date: Mapped[date] = mapped_column(Date, index=True)
    score: Mapped[int] = mapped_column(Integer)


class WeldRepair(Base):
    __tablename__ = "weld_repairs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    repair_date: Mapped[date] = mapped_column(Date, index=True)
    inspected_welds: Mapped[int] = mapped_column(Integer)
    repaired_welds: Mapped[int] = mapped_column(Integer)
