import calendar
import uuid
from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.bank_account import BankAccount
from app.models.category import Category, CategoryType
from app.models.transaction import Transaction, TransactionStatus
from app.repositories.transaction_repository import TransactionRepository
from app.schemas.dashboard import (
    CashFlowPoint,
    CashFlowResponse,
    CategoryBreakdown,
    CategoryBreakdownItem,
    CategoryTotal,
    CounterpartyTotal,
    DashboardInsights,
    DashboardSummary,
)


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


def get_current_balance(db: Session, tenant_id: uuid.UUID) -> Decimal:
    """RN03: initial balance of active accounts plus every paid transaction
    against them, to date — never scoped to a reporting period."""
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
    return initial_balance + paid_income_to_date - paid_expenses_to_date


def get_summary(
    db: Session, tenant_id: uuid.UUID, *, date_from: date | None, date_to: date | None
) -> DashboardSummary:
    """Period income/expenses only count paid (realized) transactions,
    matching what "actually happened" this period."""
    period_start, period_end = _resolve_period(date_from, date_to)
    balance = get_current_balance(db, tenant_id)

    tx_repo = TransactionRepository(db, tenant_id)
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


def _pct_change(current: Decimal, previous: Decimal) -> Decimal | None:
    """None when there's no meaningful baseline to compare against."""
    if previous == 0:
        return None
    return ((current - previous) / previous * 100).quantize(Decimal("0.01"))


def _previous_period(period_start: date, period_end: date) -> tuple[date, date]:
    duration_days = (period_end - period_start).days + 1
    previous_end = period_start - timedelta(days=1)
    previous_start = previous_end - timedelta(days=duration_days - 1)
    return previous_start, previous_end


def _top_expense_category(
    db: Session, tenant_id: uuid.UUID, period_start: date, period_end: date
) -> CategoryTotal | None:
    stmt = (
        select(Category.id, Category.name, func.sum(Transaction.amount).label("total"))
        .join(Category, Category.id == Transaction.category_id)
        .where(
            Transaction.tenant_id == tenant_id,
            Transaction.deleted.is_(False),
            Transaction.type == CategoryType.EXPENSE,
            Transaction.status == TransactionStatus.PAID,
            Transaction.due_date >= period_start,
            Transaction.due_date <= period_end,
        )
        .group_by(Category.id, Category.name)
        .order_by(func.sum(Transaction.amount).desc())
        .limit(1)
    )
    row = db.execute(stmt).first()
    if row is None:
        return None
    return CategoryTotal(category_id=row.id, name=row.name, total=row.total)


def _top_counterparty(
    db: Session, tenant_id: uuid.UUID, period_start: date, period_end: date, type_: CategoryType
) -> CounterpartyTotal | None:
    stmt = (
        select(Transaction.counterparty, func.sum(Transaction.amount).label("total"))
        .where(
            Transaction.tenant_id == tenant_id,
            Transaction.deleted.is_(False),
            Transaction.type == type_,
            Transaction.status == TransactionStatus.PAID,
            Transaction.counterparty.is_not(None),
            Transaction.due_date >= period_start,
            Transaction.due_date <= period_end,
        )
        .group_by(Transaction.counterparty)
        .order_by(func.sum(Transaction.amount).desc())
        .limit(1)
    )
    row = db.execute(stmt).first()
    if row is None:
        return None
    return CounterpartyTotal(name=row.counterparty, total=row.total)


def get_insights(
    db: Session, tenant_id: uuid.UUID, *, date_from: date | None, date_to: date | None
) -> DashboardInsights:
    """RF11: % change vs. the immediately preceding period of equal length,
    plus the period's top expense category, client, and supplier — all
    scoped to paid (realized) transactions, consistent with get_summary."""
    period_start, period_end = _resolve_period(date_from, date_to)
    previous_start, previous_end = _previous_period(period_start, period_end)

    tx_repo = TransactionRepository(db, tenant_id)

    current_income = tx_repo.sum_amount(
        type=CategoryType.INCOME,
        status=TransactionStatus.PAID,
        date_from=period_start,
        date_to=period_end,
    )
    previous_income = tx_repo.sum_amount(
        type=CategoryType.INCOME,
        status=TransactionStatus.PAID,
        date_from=previous_start,
        date_to=previous_end,
    )
    current_expenses = tx_repo.sum_amount(
        type=CategoryType.EXPENSE,
        status=TransactionStatus.PAID,
        date_from=period_start,
        date_to=period_end,
    )
    previous_expenses = tx_repo.sum_amount(
        type=CategoryType.EXPENSE,
        status=TransactionStatus.PAID,
        date_from=previous_start,
        date_to=previous_end,
    )

    return DashboardInsights(
        income_change_pct=_pct_change(current_income, previous_income),
        expenses_change_pct=_pct_change(current_expenses, previous_expenses),
        top_expense_category=_top_expense_category(db, tenant_id, period_start, period_end),
        top_client=_top_counterparty(db, tenant_id, period_start, period_end, CategoryType.INCOME),
        top_supplier=_top_counterparty(
            db, tenant_id, period_start, period_end, CategoryType.EXPENSE
        ),
        period_start=period_start,
        period_end=period_end,
    )


def _totals_by_category(
    db: Session, tenant_id: uuid.UUID, period_start: date, period_end: date, type_: CategoryType
) -> list[CategoryBreakdownItem]:
    stmt = (
        select(Category.id, Category.name, func.sum(Transaction.amount).label("total"))
        .join(Category, Category.id == Transaction.category_id)
        .where(
            Transaction.tenant_id == tenant_id,
            Transaction.deleted.is_(False),
            Transaction.type == type_,
            Transaction.status == TransactionStatus.PAID,
            Transaction.due_date >= period_start,
            Transaction.due_date <= period_end,
        )
        .group_by(Category.id, Category.name)
        .order_by(func.sum(Transaction.amount).desc())
    )
    return [
        CategoryBreakdownItem(category_id=row.id, name=row.name, total=row.total)
        for row in db.execute(stmt).all()
    ]


def get_category_breakdown(
    db: Session, tenant_id: uuid.UUID, *, date_from: date | None, date_to: date | None
) -> CategoryBreakdown:
    """RF10: paid (realized) totals per category, consistent with get_summary."""
    period_start, period_end = _resolve_period(date_from, date_to)
    return CategoryBreakdown(
        income=_totals_by_category(db, tenant_id, period_start, period_end, CategoryType.INCOME),
        expenses=_totals_by_category(db, tenant_id, period_start, period_end, CategoryType.EXPENSE),
        period_start=period_start,
        period_end=period_end,
    )
