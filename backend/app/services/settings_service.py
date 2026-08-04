import uuid

from sqlalchemy.orm import Session

from app.errors import NotFoundError
from app.models.tenant import Tenant
from app.schemas.settings import AlertSettingsUpdate


def get_alert_settings(db: Session, tenant_id: uuid.UUID) -> Tenant:
    tenant = db.get(Tenant, tenant_id)
    if tenant is None:
        raise NotFoundError("Tenant not found")
    return tenant


def update_alert_settings(db: Session, tenant_id: uuid.UUID, data: AlertSettingsUpdate) -> Tenant:
    tenant = get_alert_settings(db, tenant_id)
    updates = data.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(tenant, field, value)
    db.commit()
    db.refresh(tenant)
    return tenant
