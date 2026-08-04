import io
import uuid
from dataclasses import dataclass
from datetime import date

from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.api.deps import require_role
from app.db.session import get_db
from app.models.transaction import TransactionStatus
from app.models.user import User, UserRole
from app.schemas.transaction import (
    TransactionCreate,
    TransactionImportRequest,
    TransactionImportResponse,
    TransactionListResponse,
    TransactionRead,
    TransactionUpdate,
)
from app.services import export_service, transaction_service

router = APIRouter(prefix="/transactions", tags=["transactions"])

_can_write = require_role(UserRole.ADMIN, UserRole.FINANCEIRO)
_can_read = require_role(UserRole.ADMIN, UserRole.FINANCEIRO, UserRole.VISUALIZADOR)


@dataclass
class TransactionFilters:
    date_from: date | None
    date_to: date | None
    bank_account_id: uuid.UUID | None
    category_id: uuid.UUID | None
    cost_center_id: uuid.UUID | None
    status: TransactionStatus | None
    search: str | None


def transaction_filters(
    date_from: date | None = None,
    date_to: date | None = None,
    bank_account_id: uuid.UUID | None = None,
    category_id: uuid.UUID | None = None,
    cost_center_id: uuid.UUID | None = None,
    status_: TransactionStatus | None = Query(default=None, alias="status"),
    search: str | None = None,
) -> TransactionFilters:
    return TransactionFilters(
        date_from=date_from,
        date_to=date_to,
        bank_account_id=bank_account_id,
        category_id=category_id,
        cost_center_id=cost_center_id,
        status=status_,
        search=search,
    )


@router.get("", response_model=TransactionListResponse)
def list_transactions(
    filters: TransactionFilters = Depends(transaction_filters),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(_can_read),
) -> TransactionListResponse:
    items, total = transaction_service.list_transactions(
        db,
        current_user.tenant_id,
        date_from=filters.date_from,
        date_to=filters.date_to,
        bank_account_id=filters.bank_account_id,
        category_id=filters.category_id,
        cost_center_id=filters.cost_center_id,
        status=filters.status,
        search=filters.search,
        limit=limit,
        offset=offset,
    )
    return TransactionListResponse(items=items, total=total, limit=limit, offset=offset)


@router.post("", response_model=TransactionRead, status_code=status.HTTP_201_CREATED)
def create_transaction(
    data: TransactionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(_can_write),
) -> TransactionRead:
    return transaction_service.create_transaction(db, current_user.tenant_id, current_user.id, data)


@router.post(
    "/import", response_model=TransactionImportResponse, status_code=status.HTTP_201_CREATED
)
def import_transactions(
    data: TransactionImportRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(_can_write),
) -> TransactionImportResponse:
    return transaction_service.import_transactions(
        db, current_user.tenant_id, current_user.id, data
    )


@router.get("/export/excel")
def export_excel(
    filters: TransactionFilters = Depends(transaction_filters),
    db: Session = Depends(get_db),
    current_user: User = Depends(_can_read),
) -> StreamingResponse:
    content = export_service.export_transactions_excel(
        db,
        current_user.tenant_id,
        date_from=filters.date_from,
        date_to=filters.date_to,
        bank_account_id=filters.bank_account_id,
        category_id=filters.category_id,
        cost_center_id=filters.cost_center_id,
        status=filters.status,
        search=filters.search,
    )
    return StreamingResponse(
        io.BytesIO(content),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=lancamentos.xlsx"},
    )


@router.get("/export/pdf")
def export_pdf(
    filters: TransactionFilters = Depends(transaction_filters),
    db: Session = Depends(get_db),
    current_user: User = Depends(_can_read),
) -> StreamingResponse:
    content = export_service.export_financial_report_pdf(
        db,
        current_user.tenant_id,
        date_from=filters.date_from,
        date_to=filters.date_to,
        bank_account_id=filters.bank_account_id,
        category_id=filters.category_id,
        cost_center_id=filters.cost_center_id,
        status=filters.status,
        search=filters.search,
    )
    return StreamingResponse(
        io.BytesIO(content),
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=resumo-financeiro.pdf"},
    )


@router.get("/{transaction_id}", response_model=TransactionRead)
def get_transaction(
    transaction_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(_can_read),
) -> TransactionRead:
    return transaction_service.get_transaction(db, current_user.tenant_id, transaction_id)


@router.patch("/{transaction_id}", response_model=TransactionRead)
def update_transaction(
    transaction_id: uuid.UUID,
    data: TransactionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(_can_write),
) -> TransactionRead:
    return transaction_service.update_transaction(db, current_user.tenant_id, transaction_id, data)


@router.delete("/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction(
    transaction_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(_can_write),
) -> None:
    transaction_service.delete_transaction(db, current_user.tenant_id, transaction_id)
