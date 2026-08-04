from app.models.alert import Alert
from app.repositories.base import BaseTenantRepository


class AlertRepository(BaseTenantRepository[Alert]):
    model = Alert
