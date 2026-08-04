import calendar
import uuid
from datetime import date
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.bank_account import BankAccount
from app.models.category import CategoryType
from app.models.transaction import TransactionStatus
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.dashboard import CashFlowPoint, CashFlowResponse, DashboardSummary


def _default_period() -> tuple[date, date]:
    today = date.today()
    last_day = calendar.monthrange(today.year, today.month)[1]
    return today.replace(day=1), today.replace(day=last_day)


def _resolve_period(date_from: date | None, date_to: date | None) -> tuple[date, date]:
    if date_from is not None and date_to is not None:
        return date_from, date_to
    return _default_period()


def _active_account_ids(db: Session, tenant_id: uuid.UUID) -> list[uuid.UUID]:
    stmt = select(BankAccount.id).where(
        BankAccount.tenant_id == tenant_id, BankAccount.is_active.is_(True)
    )
    return list(db.execute(stmt).scalars().all())


def get_summary(
    db: Session, tenant_id: uuid.UUID, *, date_from: date | None, date_to: date | None
) -> DashboardSummary:
    """RN03: balance is the sum of active accounts' initial balance plus
    every paid transaction against them, to date — not scoped to the
    requested period. Period income/expenses only count paid (realized)
    transactions, matching what "actually happened" this period.
    """
    period_start, period_end = _resolve_period(date_from, date_to)
    active_account_ids = _active_account_ids(db, tenant_id)

    initial_balance = db.scalar(
        select(func.coalesce(func.sum(BankAccount.initial_balance), 0)).where(
            BankAccount.tenant_id == tenant_id, BankAccount.is_active.is_(True)
        )
    ) or Decimal("0")

    tx_repo = TransactionRepository(db, tenant_id)

    paid_income_to_date = tx_repo.sum_amount(
        type=CategoryType.INCOME,
        status=TransactionStatus.PAID,
        bank_account_ids=active_account_ids,
    )
    paid_expenses_to_date = tx_repo.sum_amount(
        type=CategoryType.EXPENSE,
        status=TransactionStatus.PAID,
        bank_account_ids=active_account_ids,
    )
    balance = initial_balance + paid_income_to_date - paid_expenses_to_date

    period_income = tx_repo.sum_amount(
        type=CategoryType.INCOME,
        status=TransactionStatus.PAID,
        date_from=period_start,
        date_to=period_end,
    )
    period_expenses = tx_repo.sum_amount(
        type=CategoryType.EXPENSE,
        status=TransactionStatus.PAID,
        date_from=period_start,
        date_to=period_end,
    )

    return DashboardSummary(
        balance=balance,
        income=period_income,
        expenses=period_expenses,
        profit=period_income - period_expenses,
        period_start=period_start,
        period_end=period_end,
    )


def get_cash_flow(
    db: Session, tenant_id: uuid.UUID, *, date_from: date | None, date_to: date | None
) -> CashFlowResponse:
    """RN04: pending transactions are excluded from the current balance but
    do enter the cash-flow projection, so this includes paid and pending."""
    period_start, period_end = _resolve_period(date_from, date_to)

    rows = TransactionRepository(db, tenant_id).cash_flow(
        date_from=period_start, date_to=period_end
    )

    by_date: dict[date, dict[str, Decimal]] = {}
    for due_date, tx_type, total in rows:
        entry = by_date.setdefault(due_date, {"income": Decimal("0"), "expenses": Decimal("0")})
        key = "income" if tx_type == CategoryType.INCOME else "expenses"
        entry[key] = total

    points = [
        CashFlowPoint(
            date=d, income=v["income"], expenses=v["expenses"], net=v["income"] - v["expenses"]
        )
        for d, v in sorted(by_date.items())
    ]

    return CashFlowResponse(period_start=period_start, period_end=period_end, points=points)
