import uuid
from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.email import send_email
from app.core.logging import get_logger
from app.errors import NotFoundError
from app.models.alert import Alert, AlertType
from app.models.category import CategoryType
from app.models.tenant import Tenant
from app.models.transaction import Transaction, TransactionStatus
from app.repositories.alert_repository import AlertRepository
from app.services.dashboard_service import get_current_balance

logger = get_logger(__name__)

DUE_SOON_DAYS = 7  # RN09
CASH_FLOW_PROJECTION_DAYS = 30
UNUSUAL_EXPENSE_MULTIPLIER = Decimal("1.5")  # RN10
UNUSUAL_EXPENSE_LOOKBACK = 6

_CRITICAL_TYPES = {AlertType.OVERDUE, AlertType.NEGATIVE_CASH_FLOW}

Detected = tuple[AlertType, str | None, str]


def list_alerts(db: Session, tenant_id: uuid.UUID) -> list[Alert]:
    return _regenerate(db, tenant_id)


def mark_read(db: Session, tenant_id: uuid.UUID, alert_id: uuid.UUID) -> Alert:
    alert = AlertRepository(db, tenant_id).update(alert_id, is_read=True)
    if alert is None:
        raise NotFoundError("Alert not found")
    db.commit()
    return alert


def _regenerate(db: Session, tenant_id: uuid.UUID) -> list[Alert]:
    """Alerts have no scheduler behind them — they're (re)computed every
    time the list is requested. Existing rows are replaced so resolved
    conditions (e.g. a transaction that got paid) disappear, but each
    detected condition's is_read state survives the regeneration."""
    repo = AlertRepository(db, tenant_id)
    existing = repo.list(limit=1000)
    previous_read_state = {(a.type, a.reference_id): a.is_read for a in existing}
    for alert in existing:
        db.delete(alert)

    detected: list[Detected] = [
        *_detect_due_soon_and_overdue(db, tenant_id),
        *_detect_negative_cash_flow(db, tenant_id),
        *_detect_unusual_expenses(db, tenant_id),
    ]

    new_alerts: list[Alert] = []
    newly_created_critical: list[Alert] = []
    for alert_type, reference_id, message in detected:
        key = (alert_type, reference_id)
        is_read = previous_read_state.get(key, False)
        alert = Alert(
            tenant_id=tenant_id,
            type=alert_type,
            reference_id=reference_id,
            message=message,
            is_read=is_read,
        )
        db.add(alert)
        new_alerts.append(alert)
        if alert_type in _CRITICAL_TYPES and key not in previous_read_state:
            newly_created_critical.append(alert)

    db.commit()
    for alert in new_alerts:
        db.refresh(alert)

    if newly_created_critical:
        _notify_critical_alerts(db, tenant_id, newly_created_critical)

    return sorted(new_alerts, key=lambda a: a.created_at, reverse=True)


def _notify_critical_alerts(db: Session, tenant_id: uuid.UUID, alerts: list[Alert]) -> None:
    tenant = db.get(Tenant, tenant_id)
    if tenant is None or not tenant.alert_email_enabled or not tenant.alert_notify_email:
        return

    body = "\n".join(f"- {alert.message}" for alert in alerts)
    send_email(
        to=tenant.alert_notify_email,
        subject=f"FinanceFlow: {len(alerts)} novo(s) alerta(s) crítico(s)",
        body=body,
    )


def format_days(days: int) -> str:
    """Quantidade de dias por extenso, no singular ou no plural ("1 dia", "3 dias")."""
    return f"{days} dia" if days == 1 else f"{days} dias"


def _detect_due_soon_and_overdue(db: Session, tenant_id: uuid.UUID) -> list[Detected]:
    today = date.today()
    threshold = today + timedelta(days=DUE_SOON_DAYS)

    stmt = select(Transaction).where(
        Transaction.tenant_id == tenant_id,
        Transaction.deleted.is_(False),
        Transaction.status == TransactionStatus.PENDING,
        Transaction.due_date <= threshold,
    )

    detected: list[Detected] = []
    for tx in db.execute(stmt).scalars().all():
        if tx.due_date < today:
            days_overdue = (today - tx.due_date).days
            message = f'"{tx.description}" está vencido há {format_days(days_overdue)}'
            detected.append((AlertType.OVERDUE, str(tx.id), message))
        else:
            days_left = (tx.due_date - today).days
            message = (
                f'"{tx.description}" vence hoje'
                if days_left == 0
                else f'"{tx.description}" vence em {format_days(days_left)}'
            )
            detected.append((AlertType.DUE_SOON, str(tx.id), message))
    return detected


def _detect_negative_cash_flow(db: Session, tenant_id: uuid.UUID) -> list[Detected]:
    today = date.today()
    horizon = today + timedelta(days=CASH_FLOW_PROJECTION_DAYS)
    running_balance = get_current_balance(db, tenant_id)

    stmt = (
        select(Transaction.due_date, Transaction.type, Transaction.amount)
        .where(
            Transaction.tenant_id == tenant_id,
            Transaction.deleted.is_(False),
            Transaction.status == TransactionStatus.PENDING,
            Transaction.due_date >= today,
            Transaction.due_date <= horizon,
        )
        .order_by(Transaction.due_date)
    )
    for due_date, tx_type, amount in db.execute(stmt).all():
        running_balance += amount if tx_type == CategoryType.INCOME else -amount
        if running_balance < 0:
            message = f"Fluxo de caixa projetado fica negativo em {due_date.strftime('%d/%m/%Y')}"
            return [(AlertType.NEGATIVE_CASH_FLOW, f"projection:{today.isoformat()}", message)]
    return []


def _detect_unusual_expenses(db: Session, tenant_id: uuid.UUID) -> list[Detected]:
    """RN10: an expense is unusual when it exceeds the average of the same
    category's last 6 occurrences by more than 50%. Requires a full history
    of 6 prior occurrences — new categories don't have enough data to judge."""
    lookback_start = date.today() - timedelta(days=30)
    stmt = (
        select(Transaction)
        .where(
            Transaction.tenant_id == tenant_id,
            Transaction.deleted.is_(False),
            Transaction.type == CategoryType.EXPENSE,
            Transaction.due_date >= lookback_start,
        )
        .order_by(Transaction.due_date)
    )
    recent_expenses = list(db.execute(stmt).scalars().all())

    detected: list[Detected] = []
    for tx in recent_expenses:
        history_stmt = (
            select(Transaction.amount)
            .where(
                Transaction.tenant_id == tenant_id,
                Transaction.deleted.is_(False),
                Transaction.type == CategoryType.EXPENSE,
                Transaction.category_id == tx.category_id,
                Transaction.id != tx.id,
                Transaction.due_date < tx.due_date,
            )
            .order_by(Transaction.due_date.desc())
            .limit(UNUSUAL_EXPENSE_LOOKBACK)
        )
        history = list(db.execute(history_stmt).scalars().all())
        if len(history) < UNUSUAL_EXPENSE_LOOKBACK:
            continue

        average = sum(history) / len(history)
        if average > 0 and tx.amount > average * UNUSUAL_EXPENSE_MULTIPLIER:
            excess_pct = (tx.amount / average - 1) * 100
            message = (
                f'Despesa "{tx.description}" está {excess_pct:.0f}% acima '
                f"da média histórica da categoria"
            )
            detected.append((AlertType.UNUSUAL_EXPENSE, str(tx.id), message))
    return detected
