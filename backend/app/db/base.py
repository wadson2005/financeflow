import uuid
from datetime import UTC, datetime

from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.db.types import GUID, UTCDateTime


class Base(DeclarativeBase):
    pass


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        UTCDateTime, default=lambda: datetime.now(UTC), nullable=False
    )


def new_uuid() -> uuid.UUID:
    return uuid.uuid4()


__all__ = ["Base", "GUID", "TimestampMixin", "UTCDateTime", "new_uuid"]
