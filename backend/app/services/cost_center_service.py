import uuid

from sqlalchemy.orm import Session

from app.errors import NotFoundError
from app.models.cost_center import CostCenter
from app.repositories.cost_center_repository import CostCenterRepository
from app.schemas.cost_center import CostCenterCreate, CostCenterUpdate


def list_cost_centers(db: Session, tenant_id: uuid.UUID) -> list[CostCenter]:
    return CostCenterRepository(db, tenant_id).list(limit=200)


def get_cost_center(db: Session, tenant_id: uuid.UUID, cost_center_id: uuid.UUID) -> CostCenter:
    cost_center = CostCenterRepository(db, tenant_id).get(cost_center_id)
    if cost_center is None:
        raise NotFoundError("Cost center not found")
    return cost_center


def create_cost_center(db: Session, tenant_id: uuid.UUID, data: CostCenterCreate) -> CostCenter:
    cost_center = CostCenterRepository(db, tenant_id).create(**data.model_dump())
    db.commit()
    return cost_center


def update_cost_center(
    db: Session, tenant_id: uuid.UUID, cost_center_id: uuid.UUID, data: CostCenterUpdate
) -> CostCenter:
    updates = data.model_dump(exclude_unset=True)
    cost_center = CostCenterRepository(db, tenant_id).update(cost_center_id, **updates)
    if cost_center is None:
        raise NotFoundError("Cost center not found")
    db.commit()
    return cost_center


def deactivate_cost_center(db: Session, tenant_id: uuid.UUID, cost_center_id: uuid.UUID) -> None:
    cost_center = CostCenterRepository(db, tenant_id).update(cost_center_id, is_active=False)
    if cost_center is None:
        raise NotFoundError("Cost center not found")
    db.commit()
