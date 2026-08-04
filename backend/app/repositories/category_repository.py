from app.models.category import Category
from app.repositories.base import BaseTenantRepository


class CategoryRepository(BaseTenantRepository[Category]):
    model = Category
