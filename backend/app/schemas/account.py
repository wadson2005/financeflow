import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.models.bank_account import AccountType


class AccountCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=120)
    bank_name: str | None = Field(default=None, max_length=120)
    type: AccountType = AccountType.CHECKING
    initial_balance: Decimal = Decimal("0")


class AccountUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=120)
    bank_name: str | None = Field(default=None, max_length=120)
    type: AccountType | None = None
    initial_balance: Decimal | None = None


class AccountRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    bank_name: str | None
    type: AccountType
    initial_balance: Decimal
    is_active: bool
    created_at: datetime
