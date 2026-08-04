from app.models.bank_account import BankAccount
from app.repositories.base import BaseTenantRepository


class AccountRepository(BaseTenantRepository[BankAccount]):
    model = BankAccount
