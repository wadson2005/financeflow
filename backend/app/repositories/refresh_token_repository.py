from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.refresh_token import RefreshToken
from app.repositories.base import BaseTenantRepository


class RefreshTokenRepository(BaseTenantRepository[RefreshToken]):
    model = RefreshToken


def find_refresh_token_by_selector(db: Session, selector: str) -> RefreshToken | None:
    """Refresh/logout only carry the opaque token (selector.secret), not a
    valid access JWT — this is the one place allowed to query
    `RefreshToken` without a tenant filter. The record found is what
    establishes which tenant/user the token belongs to, and its secret hash
    is verified before it is ever trusted."""
    stmt = select(RefreshToken).where(RefreshToken.selector == selector)
    return db.execute(stmt).scalar_one_or_none()
