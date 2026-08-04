from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.base import BaseTenantRepository


class UserRepository(BaseTenantRepository[User]):
    model = User

    def get_by_email(self, email: str) -> User | None:
        stmt = self._scoped_query().where(User.email == email)
        return self._db.execute(stmt).scalar_one_or_none()


def find_user_by_email_across_tenants(db: Session, email: str) -> User | None:
    """Login only knows the user's email, not their tenant yet — this is the
    one place allowed to query `User` without a tenant filter. The result
    itself is what establishes which tenant the session belongs to."""
    stmt = select(User).where(User.email == email)
    return db.execute(stmt).scalar_one_or_none()
