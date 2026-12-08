from datetime import UTC, datetime

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.logging import get_logger
from app.core.security import (
    create_access_token,
    generate_refresh_token,
    hash_password,
    refresh_token_expiry,
    split_refresh_token,
    verify_password,
    verify_refresh_secret,
)
from app.errors import ConflictError, UnauthorizedError
from app.models.refresh_token import RefreshToken
from app.models.user import User, UserRole
from app.repositories.refresh_token_repository import (
    RefreshTokenRepository,
    find_refresh_token_by_selector,
)
from app.repositories.tenant_repository import TenantRepository
from app.repositories.user_repository import UserRepository, find_user_by_email_across_tenants
from app.schemas.auth import SignupRequest, TokenPair
from app.schemas.user import UserRead

logger = get_logger(__name__)


def signup(db: Session, data: SignupRequest) -> TokenPair:
    if find_user_by_email_across_tenants(db, data.email) is not None:
        raise ConflictError("Email already registered")

    tenant = TenantRepository(db).create(name=data.company_name, currency=data.currency)
    admin = UserRepository(db, tenant.id).create(
        name=data.admin_name,
        email=data.email,
        password_hash=hash_password(data.password),
        role=UserRole.ADMIN,
    )

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError("Email already registered") from exc

    logger.info("Signup tenant=%s admin=%s", tenant.id, admin.id)
    return _issue_token_pair(db, admin)


def login(db: Session, email: str, password: str) -> TokenPair:
    user = find_user_by_email_across_tenants(db, email)
    if user is None or not user.is_active or not verify_password(password, user.password_hash):
        # Never log the e-mail or password attempted (RNF12); the user id is
        # only known — and only logged — when the account exists.
        logger.warning("Login failed user=%s", user.id if user is not None else "unknown")
        raise UnauthorizedError("Invalid email or password")

    logger.info("Login tenant=%s user=%s", user.tenant_id, user.id)
    return _issue_token_pair(db, user)


def refresh(db: Session, raw_token: str) -> TokenPair:
    stored, _secret = _resolve_refresh_token(db, raw_token)

    # Rotation: the presented token is single-use, revoke it immediately.
    stored.revoked_at = datetime.now(UTC)

    user = db.get(User, stored.user_id)
    if user is None or not user.is_active:
        raise UnauthorizedError("Invalid refresh token")

    db.commit()
    return _issue_token_pair(db, user)


def logout(db: Session, raw_token: str) -> None:
    parts = split_refresh_token(raw_token)
    if parts is None:
        return
    selector, _secret = parts
    stored = find_refresh_token_by_selector(db, selector)
    if stored is not None and stored.revoked_at is None:
        stored.revoked_at = datetime.now(UTC)
        db.commit()


def _resolve_refresh_token(db: Session, raw_token: str) -> tuple[RefreshToken, str]:
    parts = split_refresh_token(raw_token)
    if parts is None:
        raise UnauthorizedError("Invalid refresh token")
    selector, secret = parts

    stored = find_refresh_token_by_selector(db, selector)
    if stored is None or stored.revoked_at is not None:
        raise UnauthorizedError("Invalid refresh token")
    if stored.expires_at < datetime.now(UTC):
        raise UnauthorizedError("Refresh token expired")
    if not verify_refresh_secret(secret, stored.secret_hash):
        raise UnauthorizedError("Invalid refresh token")

    return stored, secret


def _issue_token_pair(db: Session, user: User) -> TokenPair:
    access_token = create_access_token(
        user_id=user.id, tenant_id=user.tenant_id, role=user.role.value
    )

    raw_refresh, selector, secret_hash = generate_refresh_token()
    RefreshTokenRepository(db, user.tenant_id).create(
        user_id=user.id,
        selector=selector,
        secret_hash=secret_hash,
        expires_at=refresh_token_expiry(),
    )
    db.commit()

    return TokenPair(
        access_token=access_token,
        refresh_token=raw_refresh,
        user=UserRead.model_validate(user),
    )
