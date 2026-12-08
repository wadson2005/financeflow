import uuid
from datetime import date
from decimal import Decimal

from pydantic import BaseModel


class DashboardSummary(BaseModel):
    balance: Decimal
    income: Decimal
    expenses: Decimal
    profit: Decimal
    period_start: date
    period_end: date


class CashFlowPoint(BaseModel):
    date: date
    income: Decimal
    expenses: Decimal
    net: Decimal


class CashFlowResponse(BaseModel):
    period_start: date
    period_end: date
    points: list[CashFlowPoint]


class CategoryTotal(BaseModel):
    category_id: uuid.UUID
    name: str
    total: Decimal


class CounterpartyTotal(BaseModel):
    name: str
    total: Decimal


class DashboardInsights(BaseModel):
    income_change_pct: Decimal | None
    expenses_change_pct: Decimal | None
    top_expense_category: CategoryTotal | None
    top_client: CounterpartyTotal | None
    top_supplier: CounterpartyTotal | None
    period_start: date
    period_end: date


class CategoryBreakdownItem(BaseModel):
    category_id: uuid.UUID
    name: str
    total: Decimal


class CategoryBreakdown(BaseModel):
    """RF10: paid income and expenses grouped by category for the period,
    each list sorted by total, largest first."""

    income: list[CategoryBreakdownItem]
    expenses: list[CategoryBreakdownItem]
    period_start: date
    period_end: date
