from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

# Currencies the frontend knows how to format. Kept as an explicit list
# (rather than any ISO 4217 code) so a typo can't silently break display.
SupportedCurrency = Literal["BRL", "USD", "EUR"]


class AlertSettingsRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    alert_email_enabled: bool
    alert_notify_email: EmailStr | None


class AlertSettingsUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    alert_email_enabled: bool | None = None
    alert_notify_email: EmailStr | None = None


class CompanySettingsRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    currency: str
    fiscal_year_start_month: int


class CompanySettingsUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=120)
    currency: SupportedCurrency | None = None
    fiscal_year_start_month: int | None = Field(default=None, ge=1, le=12)
