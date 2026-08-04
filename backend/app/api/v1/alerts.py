import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.alert import AlertRead
from app.services import alert_service

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("", response_model=list[AlertRead])
def list_alerts(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
) -> list[AlertRead]:
    return alert_service.list_alerts(db, current_user.tenant_id)


@router.patch("/{alert_id}/read", response_model=AlertRead)
def mark_alert_read(
    alert_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AlertRead:
    return alert_service.mark_read(db, current_user.tenant_id, alert_id)
