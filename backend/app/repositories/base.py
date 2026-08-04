import uuid
from typing import Any, Protocol

from sqlalchemy import select
from sqlalchemy.orm import Session


class TenantScopedModel(Protocol):
    id: Any
    tenant_id: Any


class BaseTenantRepository[ModelType: TenantScopedModel]:
    """Base repository enforcing tenant isolation by construction.

    Every public method routes through `_scoped_query`, the single place
    where the `tenant_id` filter is applied — there is no public method
    that returns a query without it. Subclasses only need to set `model`.
    """

    model: type[ModelType]

    def __init__(self, db: Session, tenant_id: uuid.UUID) -> None:
        self._db = db
        self._tenant_id = tenant_id

    def _scoped_query(self):
        return select(self.model).where(self.model.tenant_id == self._tenant_id)

    def get(self, id: uuid.UUID) -> ModelType | None:
        stmt = self._scoped_query().where(self.model.id == id)
        return self._db.execute(stmt).scalar_one_or_none()

    def list(self, *, limit: int = 50, offset: int = 0, **filters: Any) -> list[ModelType]:
        stmt = self._scoped_query()
        for field, value in filters.items():
            stmt = stmt.where(getattr(self.model, field) == value)
        stmt = stmt.offset(offset).limit(limit)
        return list(self._db.execute(stmt).scalars().all())

    def create(self, **data: Any) -> ModelType:
        data.pop("tenant_id", None)
        instance = self.model(tenant_id=self._tenant_id, **data)
        self._db.add(instance)
        self._db.flush()
        return instance

    def update(self, id: uuid.UUID, **data: Any) -> ModelType | None:
        instance = self.get(id)
        if instance is None:
            return None
        data.pop("tenant_id", None)
        for field, value in data.items():
            setattr(instance, field, value)
        self._db.flush()
        return instance

    def delete(self, id: uuid.UUID) -> bool:
        instance = self.get(id)
        if instance is None:
            return False
        self._db.delete(instance)
        self._db.flush()
        return True
