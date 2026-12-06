import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import GUID, Base, TimestampMixin, new_uuid

if TYPE_CHECKING:
    from app.models.user import User


class Tenant(Base, TimestampMixin):
    __tablename__ = "tenants"

    id: Mapped[uuid.UUID] = mapped_column(GUID, primary_key=True, default=new_uuid)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="BRL")
    # RF18 — month (1-12) in which the company's fiscal year starts.
    fiscal_year_start_month: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    # RF13 — alert email preferences (RN09/RN10 thresholds stay fixed).
    alert_email_enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    alert_notify_email: Mapped[str | None] = mapped_column(String(255), nullable=True)

    users: Mapped[list["User"]] = relationship(back_populates="tenant")
