import uuid

from sqlalchemy.orm import Session

from app.errors import NotFoundError
from app.models.bank_account import BankAccount
from app.repositories.account_repository import AccountRepository
from app.schemas.account import AccountCreate, AccountUpdate


def list_accounts(db: Session, tenant_id: uuid.UUID) -> list[BankAccount]:
    return AccountRepository(db, tenant_id).list(limit=200)


def get_account(db: Session, tenant_id: uuid.UUID, account_id: uuid.UUID) -> BankAccount:
    account = AccountRepository(db, tenant_id).get(account_id)
    if account is None:
        raise NotFoundError("Bank account not found")
    return account


def create_account(db: Session, tenant_id: uuid.UUID, data: AccountCreate) -> BankAccount:
    account = AccountRepository(db, tenant_id).create(**data.model_dump())
    db.commit()
    return account


def update_account(
    db: Session, tenant_id: uuid.UUID, account_id: uuid.UUID, data: AccountUpdate
) -> BankAccount:
    updates = data.model_dump(exclude_unset=True)
    account = AccountRepository(db, tenant_id).update(account_id, **updates)
    if account is None:
        raise NotFoundError("Bank account not found")
    db.commit()
    return account


def deactivate_account(db: Session, tenant_id: uuid.UUID, account_id: uuid.UUID) -> None:
    account = AccountRepository(db, tenant_id).update(account_id, is_active=False)
    if account is None:
        raise NotFoundError("Bank account not found")
    db.commit()
