from app.models.cost_center import CostCenter
from app.repositories.base import BaseTenantRepository


class CostCenterRepository(BaseTenantRepository[CostCenter]):
    model = CostCenter
