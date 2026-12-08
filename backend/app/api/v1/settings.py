from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_role
from app.db.session import get_db
from app.models.user import User, UserRole
from app.schemas.settings import (
    AlertSettingsRead,
    AlertSettingsUpdate,
    CompanySettingsRead,
    CompanySettingsUpdate,
)
from app.services import settings_service

router = APIRouter(prefix="/settings", tags=["settings"])

_admin_only = require_role(UserRole.ADMIN)


@router.get("/company", response_model=CompanySettingsRead)
def get_company_settings(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
) -> CompanySettingsRead:
    # Readable by every role: the UI needs the company name and currency.
    return settings_service.get_company_settings(db, current_user.tenant_id)


@router.patch("/company", response_model=CompanySettingsRead)
def update_company_settings(
    data: CompanySettingsUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(_admin_only),
) -> CompanySettingsRead:
    return settings_service.update_company_settings(db, current_user.tenant_id, data)


@router.get("/alerts", response_model=AlertSettingsRead)
def get_alert_settings(
    db: Session = Depends(get_db), current_user: User = Depends(_admin_only)
) -> AlertSettingsRead:
    return settings_service.get_alert_settings(db, current_user.tenant_id)


@router.patch("/alerts", response_model=AlertSettingsRead)
def update_alert_settings(
    data: AlertSettingsUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(_admin_only),
) -> AlertSettingsRead:
    return settings_service.update_alert_settings(db, current_user.tenant_id, data)
