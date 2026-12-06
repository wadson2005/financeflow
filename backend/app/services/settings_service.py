import uuid

from sqlalchemy.orm import Session

from app.core.logging import get_logger
from app.errors import NotFoundError
from app.models.tenant import Tenant
from app.repositories.tenant_repository import TenantRepository
from app.schemas.settings import AlertSettingsUpdate, CompanySettingsUpdate

logger = get_logger(__name__)


def _get_tenant(db: Session, tenant_id: uuid.UUID) -> Tenant:
    tenant = TenantRepository(db).get(tenant_id)
    if tenant is None:
        raise NotFoundError("Tenant not found")
    return tenant


def _apply_updates(db: Session, tenant: Tenant, updates: dict) -> Tenant:
    for field, value in updates.items():
        setattr(tenant, field, value)
    db.commit()
    db.refresh(tenant)
    return tenant


def get_alert_settings(db: Session, tenant_id: uuid.UUID) -> Tenant:
    return _get_tenant(db, tenant_id)


def update_alert_settings(db: Session, tenant_id: uuid.UUID, data: AlertSettingsUpdate) -> Tenant:
    tenant = _get_tenant(db, tenant_id)
    return _apply_updates(db, tenant, data.model_dump(exclude_unset=True))


def get_company_settings(db: Session, tenant_id: uuid.UUID) -> Tenant:
    return _get_tenant(db, tenant_id)


def update_company_settings(
    db: Session, tenant_id: uuid.UUID, data: CompanySettingsUpdate
) -> Tenant:
    tenant = _get_tenant(db, tenant_id)
    # None means "not sent" for every field here; none of them is nullable.
    updates = {k: v for k, v in data.model_dump(exclude_unset=True).items() if v is not None}
    tenant = _apply_updates(db, tenant, updates)
    logger.info("Company settings updated tenant=%s fields=%s", tenant_id, sorted(updates))
    return tenant
