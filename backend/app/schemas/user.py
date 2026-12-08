import uuid

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.user import UserRole


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    tenant_id: uuid.UUID
    name: str
    email: EmailStr
    role: UserRole
    avatar_url: str | None
    is_active: bool


class UserInvite(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    role: UserRole = UserRole.VISUALIZADOR


class UserAdminUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    role: UserRole | None = None
    is_active: bool | None = None


class UserProfileUpdate(BaseModel):
    """Changing the password or the e-mail (the login identifier) requires
    `current_password`, so a hijacked session can't take over the account."""

    model_config = ConfigDict(extra="forbid")

    name: str | None = Field(default=None, min_length=1, max_length=120)
    email: EmailStr | None = None
    password: str | None = Field(default=None, min_length=8, max_length=72)
    current_password: str | None = Field(default=None, max_length=72)
    avatar_url: str | None = Field(default=None, max_length=500)
