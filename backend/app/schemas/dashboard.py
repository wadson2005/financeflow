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
