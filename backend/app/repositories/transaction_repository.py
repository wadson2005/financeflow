import uuid
from datetime import date
from decimal import Decimal

from sqlalchemy import func, or_, select

from app.models.category import CategoryType
from app.models.transaction import Transaction, TransactionStatus
from app.repositories.base import BaseTenantRepository


class TransactionRepository(BaseTenantRepository[Transaction]):
    model = Transaction

    def _scoped_query(self):
        # Soft-deleted transactions (RN12) are never visible through any
        # method inherited from BaseTenantRepository (get/list/update/...).
        return super()._scoped_query().where(Transaction.deleted.is_(False))

    def search(
        self,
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
        stmt = self._scoped_query()

        if date_from is not None:
            stmt = stmt.where(Transaction.due_date >= date_from)
        if date_to is not None:
            stmt = stmt.where(Transaction.due_date <= date_to)
        if bank_account_id is not None:
            stmt = stmt.where(Transaction.bank_account_id == bank_account_id)
        if category_id is not None:
            stmt = stmt.where(Transaction.category_id == category_id)
        if cost_center_id is not None:
            stmt = stmt.where(Transaction.cost_center_id == cost_center_id)
        if status is not None:
            stmt = stmt.where(Transaction.status == status)
        if search:
            pattern = f"%{search}%"
            stmt = stmt.where(
                or_(
                    Transaction.description.ilike(pattern),
                    Transaction.counterparty.ilike(pattern),
                )
            )

        total = self._db.scalar(select(func.count()).select_from(stmt.subquery())) or 0

        stmt = stmt.order_by(Transaction.due_date.desc(), Transaction.created_at.desc())
        stmt = stmt.offset(offset).limit(limit)
        items = list(self._db.execute(stmt).scalars().all())

        return items, total

    def sum_amount(
        self,
        *,
        type: CategoryType,
        status: TransactionStatus | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
        bank_account_ids: list[uuid.UUID] | None = None,
    ) -> Decimal:
        stmt = select(func.coalesce(func.sum(Transaction.amount), 0)).where(
            Transaction.tenant_id == self._tenant_id,
            Transaction.deleted.is_(False),
            Transaction.type == type,
        )
        if status is not None:
            stmt = stmt.where(Transaction.status == status)
        if date_from is not None:
            stmt = stmt.where(Transaction.due_date >= date_from)
        if date_to is not None:
            stmt = stmt.where(Transaction.due_date <= date_to)
        if bank_account_ids is not None:
            stmt = stmt.where(Transaction.bank_account_id.in_(bank_account_ids))
        return self._db.scalar(stmt)

    def cash_flow(
        self, *, date_from: date, date_to: date
    ) -> list[tuple[date, CategoryType, Decimal]]:
        stmt = (
            select(
                Transaction.due_date,
                Transaction.type,
                func.sum(Transaction.amount),
            )
            .where(
                Transaction.tenant_id == self._tenant_id,
                Transaction.deleted.is_(False),
                Transaction.due_date >= date_from,
                Transaction.due_date <= date_to,
            )
            .group_by(Transaction.due_date, Transaction.type)
            .order_by(Transaction.due_date)
        )
        return list(self._db.execute(stmt).all())
