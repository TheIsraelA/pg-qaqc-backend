from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class NumberCounter(Base):
    __tablename__ = "number_counters"

    # One row per sequence, e.g. "2026" if numbers reset every year
    key: Mapped[str] = mapped_column(String(50), primary_key=True)
    last_value: Mapped[int] = mapped_column(Integer, default=0)