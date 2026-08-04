from pydantic import BaseModel, ConfigDict, EmailStr


class AlertSettingsRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    alert_email_enabled: bool
    alert_notify_email: EmailStr | None


class AlertSettingsUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    alert_email_enabled: bool | None = None
    alert_notify_email: EmailStr | None = None
