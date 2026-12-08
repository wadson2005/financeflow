from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.dashboard import (
    CashFlowResponse,
    CategoryBreakdown,
    DashboardInsights,
    DashboardSummary,
)
from app.services import dashboard_service

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def get_summary(
    date_from: date | None = None,
    date_to: date | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DashboardSummary:
    return dashboard_service.get_summary(
        db, current_user.tenant_id, date_from=date_from, date_to=date_to
    )


@router.get("/cash-flow", response_model=CashFlowResponse)
def get_cash_flow(
    date_from: date | None = None,
    date_to: date | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> CashFlowResponse:
    return dashboard_service.get_cash_flow(
        db, current_user.tenant_id, date_from=date_from, date_to=date_to
    )


@router.get("/insights", response_model=DashboardInsights)
def get_insights(
    date_from: date | None = None,
    date_to: date | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> DashboardInsights:
    return dashboard_service.get_insights(
        db, current_user.tenant_id, date_from=date_from, date_to=date_to
    )


@router.get("/by-category", response_model=CategoryBreakdown)
def get_category_breakdown(
    date_from: date | None = None,
    date_to: date | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> CategoryBreakdown:
    return dashboard_service.get_category_breakdown(
        db, current_user.tenant_id, date_from=date_from, date_to=date_to
    )
