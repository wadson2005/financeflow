import calendar
import uuid
from datetime import date, timedelta

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.logging import get_logger
from app.errors import ConflictError, NotFoundError
from app.models.transaction import RecurrenceFrequency, Transaction, TransactionStatus
from app.repositories.account_repository import AccountRepository
from app.repositories.category_repository import CategoryRepository
from app.repositories.cost_center_repository import CostCenterRepository
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.transaction import (
    TransactionCreate,
    TransactionImportError,
    TransactionImportRequest,
    TransactionImportResponse,
    TransactionUpdate,
)

logger = get_logger(__name__)


def list_transactions(
    db: Session,
    tenant_id: uuid.UUID,
    *,
    date_from: date | None = None,
    date_to: date | None = None,
    bank_account_id: uuid.UUID | None = None,
    category_id: uuid.UUID | None = None,
    cost_center_id: uuid.UUID | None = None,
    status: TransactionStatus | None = None,
    search: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[Transaction], int]:
    return TransactionRepository(db, tenant_id).search(
        date_from=date_from,
        date_to=date_to,
        bank_account_id=bank_account_id,
        category_id=category_id,
        cost_center_id=cost_center_id,
        status=status,
        search=search,
        limit=limit,
        offset=offset,
    )


def get_transaction(db: Session, tenant_id: uuid.UUID, transaction_id: uuid.UUID) -> Transaction:
    transaction = TransactionRepository(db, tenant_id).get(transaction_id)
    if transaction is None:
        raise NotFoundError("Transaction not found")
    return transaction


def _add_months(value: date, months: int) -> date:
    """Same day N months later, clamped to the month's last day (Jan 31 + 1
    month -> Feb 28/29), so a monthly series never skips a month."""
    month_index = value.month - 1 + months
    year, month = value.year + month_index // 12, month_index % 12 + 1
    day = min(value.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def _occurrence_date(start: date, frequency: RecurrenceFrequency, index: int) -> date:
    if frequency == RecurrenceFrequency.WEEKLY:
        return start + timedelta(weeks=index)
    return _add_months(start, index)


def create_transaction(
    db: Session,
    tenant_id: uuid.UUID,
    user_id: uuid.UUID,
    data: TransactionCreate,
    *,
    commit: bool = True,
) -> Transaction:
    """Creates the transaction and, for a recurring one with
    `recurrence_count`, its future occurrences as pending entries (there is
    no scheduler, so the series is materialized up front). Returns the first
    occurrence."""
    payload = data.model_dump()
    occurrences = payload.pop("recurrence_count") or 1
    _validate_references(
        db,
        tenant_id,
        bank_account_id=payload["bank_account_id"],
        category_id=payload["category_id"],
        cost_center_id=payload.get("cost_center_id"),
        type=payload["type"],
    )

    repo = TransactionRepository(db, tenant_id)
    transaction = repo.create(created_by=user_id, **payload)
    for index in range(1, occurrences):
        repo.create(
            created_by=user_id,
            **{
                **payload,
                "due_date": _occurrence_date(payload["due_date"], payload["recurrence"], index),
                "status": TransactionStatus.PENDING,
                "paid_date": None,
            },
        )
    if commit:
        db.commit()
        logger.info(
            "Transaction created tenant=%s id=%s occurrences=%d",
            tenant_id,
            transaction.id,
            occurrences,
        )
    return transaction


def update_transaction(
    db: Session, tenant_id: uuid.UUID, transaction_id: uuid.UUID, data: TransactionUpdate
) -> Transaction:
    updates = data.model_dump(exclude_unset=True)

    reference_fields = ("bank_account_id", "category_id", "cost_center_id", "type")
    if any(field in updates for field in reference_fields):
        current = get_transaction(db, tenant_id, transaction_id)
        _validate_references(
            db,
            tenant_id,
            bank_account_id=updates.get("bank_account_id", current.bank_account_id),
            category_id=updates.get("category_id", current.category_id),
            cost_center_id=updates.get("cost_center_id", current.cost_center_id),
            type=updates.get("type", current.type),
        )

    transaction = TransactionRepository(db, tenant_id).update(transaction_id, **updates)
    if transaction is None:
        raise NotFoundError("Transaction not found")
    db.commit()
    logger.info(
        "Transaction updated tenant=%s id=%s fields=%s", tenant_id, transaction_id, sorted(updates)
    )
    return transaction


def import_transactions(
    db: Session, tenant_id: uuid.UUID, user_id: uuid.UUID, data: TransactionImportRequest
) -> TransactionImportResponse:
    """RN11: import only ever creates new rows — never overwrites or
    dedupes existing ones, that's left to the user to review beforehand.
    Each row is independent: one bad row is reported and skipped, valid
    rows are still committed (partial success)."""
    created = 0
    errors: list[TransactionImportError] = []

    for index, item in enumerate(data.transactions):
        try:
            create_transaction(db, tenant_id, user_id, item, commit=False)
            db.commit()
            created += 1
        except (NotFoundError, ConflictError) as exc:
            db.rollback()
            errors.append(TransactionImportError(index=index, message=str(exc)))
        except IntegrityError:
            db.rollback()
            errors.append(
                TransactionImportError(index=index, message="Erro ao salvar o lançamento")
            )

    logger.info(
        "Transactions imported tenant=%s created=%d failed=%d", tenant_id, created, len(errors)
    )
    if errors:
        logger.warning(
            "Import errors tenant=%s: %s",
            tenant_id,
            "; ".join(f"#{e.index}: {e.message}" for e in errors[:20]),
        )
    return TransactionImportResponse(created=created, errors=errors)


def delete_transaction(db: Session, tenant_id: uuid.UUID, transaction_id: uuid.UUID) -> None:
    """RN12: transactions are never physically deleted, only flagged."""
    transaction = TransactionRepository(db, tenant_id).update(transaction_id, deleted=True)
    if transaction is None:
        raise NotFoundError("Transaction not found")
    db.commit()
    logger.info("Transaction deleted tenant=%s id=%s", tenant_id, transaction_id)


def _validate_references(
    db: Session,
    tenant_id: uuid.UUID,
    *,
    bank_account_id: uuid.UUID,
    category_id: uuid.UUID,
    cost_center_id: uuid.UUID | None,
    type: str,
) -> None:
    # Every FK is resolved through its tenant-scoped repository, never a raw
    # session lookup, so a reference from another tenant is always 404.
    account = AccountRepository(db, tenant_id).get(bank_account_id)
    if account is None:
        raise NotFoundError("Bank account not found")

    category = CategoryRepository(db, tenant_id).get(category_id)
    if category is None:
        raise NotFoundError("Category not found")
    if category.type != type:
        raise ConflictError("Transaction type must match the category's type")

    if cost_center_id is not None:
        cost_center = CostCenterRepository(db, tenant_id).get(cost_center_id)
        if cost_center is None:
            raise NotFoundError("Cost center not found")
