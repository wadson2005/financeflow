import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import require_role
from app.db.session import get_db
from app.models.user import User, UserRole
from app.schemas.account import AccountCreate, AccountRead, AccountUpdate
from app.services import account_service

router = APIRouter(prefix="/accounts", tags=["accounts"])

_can_write = require_role(UserRole.ADMIN, UserRole.FINANCEIRO)
_can_read = require_role(UserRole.ADMIN, UserRole.FINANCEIRO, UserRole.VISUALIZADOR)


@router.get("", response_model=list[AccountRead])
def list_accounts(
    db: Session = Depends(get_db), current_user: User = Depends(_can_read)
) -> list[AccountRead]:
    return account_service.list_accounts(db, current_user.tenant_id)


@router.post("", response_model=AccountRead, status_code=status.HTTP_201_CREATED)
def create_account(
    data: AccountCreate, db: Session = Depends(get_db), current_user: User = Depends(_can_write)
) -> AccountRead:
    return account_service.create_account(db, current_user.tenant_id, data)


@router.get("/{account_id}", response_model=AccountRead)
def get_account(
    account_id: uuid.UUID, db: Session = Depends(get_db), current_user: User = Depends(_can_read)
) -> AccountRead:
    return account_service.get_account(db, current_user.tenant_id, account_id)


@router.patch("/{account_id}", response_model=AccountRead)
def update_account(
    account_id: uuid.UUID,
    data: AccountUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(_can_write),
) -> AccountRead:
    return account_service.update_account(db, current_user.tenant_id, account_id, data)


@router.delete("/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
def deactivate_account(
    account_id: uuid.UUID, db: Session = Depends(get_db), current_user: User = Depends(_can_write)
) -> None:
    account_service.deactivate_account(db, current_user.tenant_id, account_id)
