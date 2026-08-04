import uuid

from sqlalchemy.orm import Session

from app.models.tenant import Tenant


class TenantRepository:
    """The only repository that is not tenant-scoped, since it creates the
    tenant itself. Used exclusively by `auth_service.signup()`."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def create(self, *, name: str, currency: str = "BRL") -> Tenant:
        tenant = Tenant(name=name, currency=currency)
        self._db.add(tenant)
        self._db.flush()
        return tenant

    def get(self, id: uuid.UUID) -> Tenant | None:
        return self._db.get(Tenant, id)
