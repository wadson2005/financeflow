import io
import uuid
from datetime import date

from fpdf import FPDF
from openpyxl import Workbook
from openpyxl.styles import Font
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.bank_account import BankAccount
from app.models.category import Category
from app.models.cost_center import CostCenter
from app.models.tenant import Tenant
from app.models.transaction import Transaction, TransactionStatus
from app.repositories.transaction_repository import TransactionRepository
from app.services.dashboard_service import get_summary

_STATUS_LABELS = {TransactionStatus.PENDING: "Pendente", TransactionStatus.PAID: "Pago"}
_TYPE_LABELS = {"income": "Receita", "expense": "Despesa"}


def _pdf_safe(text: str) -> str:
    """The core Helvetica font only supports Latin-1. User-entered text
    (descriptions, category/tenant names) can contain anything — an em
    dash, a curly quote, an emoji — so it's sanitized rather than trusted,
    to avoid crashing the export instead of embedding a Unicode font."""
    return text.encode("latin-1", errors="replace").decode("latin-1")


def _reference_names(
    db: Session, tenant_id: uuid.UUID
) -> tuple[dict[uuid.UUID, str], dict[uuid.UUID, str], dict[uuid.UUID, str]]:
    accounts = {
        row.id: row.name
        for row in db.execute(
            select(BankAccount).where(BankAccount.tenant_id == tenant_id)
        ).scalars()
    }
    categories = {
        row.id: row.name
        for row in db.execute(select(Category).where(Category.tenant_id == tenant_id)).scalars()
    }
    cost_centers = {
        row.id: row.name
        for row in db.execute(select(CostCenter).where(CostCenter.tenant_id == tenant_id)).scalars()
    }
    return accounts, categories, cost_centers


def _fetch_filtered_transactions(db: Session, tenant_id: uuid.UUID, **filters) -> list[Transaction]:
    # A generous but bounded cap — exports are meant to cover a filtered
    # slice, not the entire ledger of a large, long-lived tenant.
    items, _total = TransactionRepository(db, tenant_id).search(limit=10_000, offset=0, **filters)
    return items


def export_transactions_excel(db: Session, tenant_id: uuid.UUID, **filters) -> bytes:
    transactions = _fetch_filtered_transactions(db, tenant_id, **filters)
    accounts, categories, cost_centers = _reference_names(db, tenant_id)

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Lançamentos"
    headers = [
        "Data",
        "Descrição",
        "Tipo",
        "Categoria",
        "Conta",
        "Centro de custo",
        "Cliente/Fornecedor",
        "Status",
        "Valor",
    ]
    sheet.append(headers)
    for cell in sheet[1]:
        cell.font = Font(bold=True)

    for tx in transactions:
        signed_amount = float(tx.amount) if tx.type.value == "income" else -float(tx.amount)
        sheet.append(
            [
                tx.due_date.strftime("%d/%m/%Y"),
                tx.description,
                _TYPE_LABELS.get(tx.type.value, tx.type.value),
                categories.get(tx.category_id, "—"),
                accounts.get(tx.bank_account_id, "—"),
                cost_centers.get(tx.cost_center_id, "—") if tx.cost_center_id else "—",
                tx.counterparty or "—",
                _STATUS_LABELS.get(tx.status, tx.status.value),
                signed_amount,
            ]
        )

    for column_cells in sheet.columns:
        length = max(len(str(cell.value)) for cell in column_cells)
        sheet.column_dimensions[column_cells[0].column_letter].width = min(max(length + 2, 10), 40)

    buffer = io.BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()


def export_financial_report_pdf(
    db: Session,
    tenant_id: uuid.UUID,
    *,
    date_from: date | None,
    date_to: date | None,
    **filters,
) -> bytes:
    tenant = db.get(Tenant, tenant_id)
    tenant_name = tenant.name if tenant is not None else "FinanceFlow"

    summary = get_summary(db, tenant_id, date_from=date_from, date_to=date_to)
    transactions = _fetch_filtered_transactions(
        db, tenant_id, date_from=date_from, date_to=date_to, **filters
    )
    _accounts, categories, _cost_centers = _reference_names(db, tenant_id)

    pdf = FPDF()
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, _pdf_safe(tenant_name), new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 11)
    period_label = (
        f"Resumo financeiro - {summary.period_start.strftime('%d/%m/%Y')} a "
        f"{summary.period_end.strftime('%d/%m/%Y')}"
    )
    pdf.cell(0, 8, _pdf_safe(period_label), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    pdf.set_font("Helvetica", "B", 11)
    for label, value in (
        ("Saldo atual", summary.balance),
        ("Receitas do período", summary.income),
        ("Despesas do período", summary.expenses),
        ("Lucro do período", summary.profit),
    ):
        pdf.cell(0, 7, _pdf_safe(f"{label}: R$ {value:,.2f}"), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)

    col_widths = (22, 60, 45, 30, 23)
    headers = ("Data", "Descrição", "Categoria", "Status", "Valor")

    pdf.set_font("Helvetica", "B", 9)
    for width, header in zip(col_widths, headers, strict=True):
        pdf.cell(width, 7, _pdf_safe(header), border=1)
    pdf.ln()

    pdf.set_font("Helvetica", "", 8)
    for tx in transactions:
        signed_amount = tx.amount if tx.type.value == "income" else -tx.amount
        row = (
            tx.due_date.strftime("%d/%m/%Y"),
            tx.description[:34],
            categories.get(tx.category_id, "-")[:24],
            _STATUS_LABELS.get(tx.status, tx.status.value),
            f"R$ {signed_amount:,.2f}",
        )
        for width, value in zip(col_widths, row, strict=True):
            pdf.cell(width, 6, _pdf_safe(str(value)), border=1)
        pdf.ln()

    return bytes(pdf.output())
