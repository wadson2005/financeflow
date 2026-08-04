import enum
import uuid

from sqlalchemy import Boolean, ForeignKey, Index, String
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import GUID, Base, TimestampMixin, new_uuid


class AlertType(enum.StrEnum):
    DUE_SOON = "due_soon"
    OVERDUE = "overdue"
    NEGATIVE_CASH_FLOW = "negative_cash_flow"
    UNUSUAL_EXPENSE = "unusual_expense"


class Alert(Base, TimestampMixin):
    __tablename__ = "alerts"
    __table_args__ = (
        Index("ix_alerts_tenant_type_reference", "tenant_id", "type", "reference_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(GUID, primary_key=True, default=new_uuid)
    tenant_id: Mapped[uuid.UUID] = mapped_column(
        GUID, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True
    )
    type: Mapped[AlertType] = mapped_column(SAEnum(AlertType, name="alert_type"), nullable=False)
    # Holds a Transaction id (due_soon/overdue/unusual_expense) or a
    # synthetic key (negative_cash_flow) — never a strict FK, so a
    # transaction can be hard-referenced without the reverse being true.
    reference_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    message: Mapped[str] = mapped_column(String(500), nullable=False)
    is_read: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
