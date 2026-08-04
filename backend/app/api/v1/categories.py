import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import require_role
from app.db.session import get_db
from app.models.user import User, UserRole
from app.schemas.category import CategoryCreate, CategoryRead, CategoryUpdate
from app.services import category_service

router = APIRouter(prefix="/categories", tags=["categories"])

_can_write = require_role(UserRole.ADMIN, UserRole.FINANCEIRO)
_can_read = require_role(UserRole.ADMIN, UserRole.FINANCEIRO, UserRole.VISUALIZADOR)


@router.get("", response_model=list[CategoryRead])
def list_categories(
    db: Session = Depends(get_db), current_user: User = Depends(_can_read)
) -> list[CategoryRead]:
    return category_service.list_categories(db, current_user.tenant_id)


@router.post("", response_model=CategoryRead, status_code=status.HTTP_201_CREATED)
def create_category(
    data: CategoryCreate, db: Session = Depends(get_db), current_user: User = Depends(_can_write)
) -> CategoryRead:
    return category_service.create_category(db, current_user.tenant_id, data)


@router.get("/{category_id}", response_model=CategoryRead)
def get_category(
    category_id: uuid.UUID, db: Session = Depends(get_db), current_user: User = Depends(_can_read)
) -> CategoryRead:
    return category_service.get_category(db, current_user.tenant_id, category_id)


@router.patch("/{category_id}", response_model=CategoryRead)
def update_category(
    category_id: uuid.UUID,
    data: CategoryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(_can_write),
) -> CategoryRead:
    return category_service.update_category(db, current_user.tenant_id, category_id, data)


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def deactivate_category(
    category_id: uuid.UUID, db: Session = Depends(get_db), current_user: User = Depends(_can_write)
) -> None:
    category_service.deactivate_category(db, current_user.tenant_id, category_id)
