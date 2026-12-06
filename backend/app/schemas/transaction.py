import uuid
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.category import CategoryType
from app.models.transaction import RecurrenceFrequency, TransactionStatus

MAX_RECURRENCE_OCCURRENCES = 60


class TransactionCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    bank_account_id: uuid.UUID
    category_id: uuid.UUID
    cost_center_id: uuid.UUID | None = None
    type: CategoryType
    amount: Decimal = Field(gt=0)
    description: str = Field(min_length=1, max_length=255)
    counterparty: str | None = Field(default=None, max_length=255)
    due_date: date
    paid_date: date | None = None
    status: TransactionStatus = TransactionStatus.PENDING
    recurrence: RecurrenceFrequency | None = None
    # How many occurrences to create, including this one, when `recurrence`
    # is set. Future occurrences are generated up front as pending entries.
    recurrence_count: int | None = Field(default=None, ge=2, le=MAX_RECURRENCE_OCCURRENCES)

    @model_validator(mode="after")
    def _count_requires_recurrence(self) -> "TransactionCreate":
        if self.recurrence_count is not None and self.recurrence is None:
            raise ValueError("recurrence_count requires recurrence")
        return self


class TransactionUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    bank_account_id: uuid.UUID | None = None
    category_id: uuid.UUID | None = None
    cost_center_id: uuid.UUID | None = None
    type: CategoryType | None = None
    amount: Decimal | None = Field(default=None, gt=0)
    description: str | None = Field(default=None, min_length=1, max_length=255)
    counterparty: str | None = Field(default=None, max_length=255)
    due_date: date | None = None
    paid_date: date | None = None
    status: TransactionStatus | None = None
    recurrence: RecurrenceFrequency | None = None


class TransactionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    bank_account_id: uuid.UUID
    category_id: uuid.UUID
    cost_center_id: uuid.UUID | None
    created_by: uuid.UUID
    type: CategoryType
    amount: Decimal
    description: str
    counterparty: str | None
    due_date: date
    paid_date: date | None
    status: TransactionStatus
    recurrence: RecurrenceFrequency | None
    created_at: datetime


class TransactionListResponse(BaseModel):
    items: list[TransactionRead]
    total: int
    limit: int
    offset: int


class TransactionImportRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    transactions: list[TransactionCreate] = Field(min_length=1, max_length=1000)


class TransactionImportError(BaseModel):
    index: int
    message: str


class TransactionImportResponse(BaseModel):
    created: int
    errors: list[TransactionImportError]
