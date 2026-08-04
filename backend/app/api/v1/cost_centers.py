import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import require_role
from app.db.session import get_db
from app.models.user import User, UserRole
from app.schemas.cost_center import CostCenterCreate, CostCenterRead, CostCenterUpdate
from app.services import cost_center_service

router = APIRouter(prefix="/cost-centers", tags=["cost-centers"])

_can_write = require_role(UserRole.ADMIN, UserRole.FINANCEIRO)
_can_read = require_role(UserRole.ADMIN, UserRole.FINANCEIRO, UserRole.VISUALIZADOR)


@router.get("", response_model=list[CostCenterRead])
def list_cost_centers(
    db: Session = Depends(get_db), current_user: User = Depends(_can_read)
) -> list[CostCenterRead]:
    return cost_center_service.list_cost_centers(db, current_user.tenant_id)


@router.post("", response_model=CostCenterRead, status_code=status.HTTP_201_CREATED)
def create_cost_center(
    data: CostCenterCreate, db: Session = Depends(get_db), current_user: User = Depends(_can_write)
) -> CostCenterRead:
    return cost_center_service.create_cost_center(db, current_user.tenant_id, data)


@router.get("/{cost_center_id}", response_model=CostCenterRead)
def get_cost_center(
    cost_center_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(_can_read),
) -> CostCenterRead:
    return cost_center_service.get_cost_center(db, current_user.tenant_id, cost_center_id)


@router.patch("/{cost_center_id}", response_model=CostCenterRead)
def update_cost_center(
    cost_center_id: uuid.UUID,
    data: CostCenterUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(_can_write),
) -> CostCenterRead:
    return cost_center_service.update_cost_center(db, current_user.tenant_id, cost_center_id, data)


@router.delete("/{cost_center_id}", status_code=status.HTTP_204_NO_CONTENT)
def deactivate_cost_center(
    cost_center_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(_can_write),
) -> None:
    cost_center_service.deactivate_cost_center(db, current_user.tenant_id, cost_center_id)
