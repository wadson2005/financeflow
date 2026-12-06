import uuid

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.logging import get_logger
from app.core.security import hash_password, verify_password
from app.errors import BadRequestError, ConflictError, NotFoundError
from app.models.user import User
from app.repositories.user_repository import UserRepository, find_user_by_email_across_tenants
from app.schemas.user import UserAdminUpdate, UserInvite, UserProfileUpdate

logger = get_logger(__name__)


def list_users(db: Session, tenant_id: uuid.UUID) -> list[User]:
    return UserRepository(db, tenant_id).list(limit=200)


def invite_user(db: Session, tenant_id: uuid.UUID, data: UserInvite) -> User:
    if find_user_by_email_across_tenants(db, data.email) is not None:
        raise ConflictError("Email already registered")

    user = UserRepository(db, tenant_id).create(
        name=data.name,
        email=data.email,
        password_hash=hash_password(data.password),
        role=data.role,
    )

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError("Email already registered") from exc

    return user


def update_user_as_admin(
    db: Session, tenant_id: uuid.UUID, user_id: uuid.UUID, data: UserAdminUpdate
) -> User:
    updates = data.model_dump(exclude_unset=True)
    user = UserRepository(db, tenant_id).update(user_id, **updates)
    if user is None:
        raise NotFoundError("User not found")
    db.commit()
    return user


def update_profile(
    db: Session, tenant_id: uuid.UUID, user_id: uuid.UUID, data: UserProfileUpdate
) -> User:
    repo = UserRepository(db, tenant_id)
    user = repo.get(user_id)
    if user is None:
        raise NotFoundError("User not found")

    updates = data.model_dump(exclude_unset=True)
    current_password = updates.pop("current_password", None)

    if updates.get("email") is not None and updates["email"].lower() == user.email.lower():
        updates.pop("email")
    sensitive = [field for field in ("password", "email") if updates.get(field) is not None]
    if sensitive and (
        current_password is None or not verify_password(current_password, user.password_hash)
    ):
        raise BadRequestError("Current password is incorrect")

    if updates.get("email") is not None:
        if find_user_by_email_across_tenants(db, updates["email"]) is not None:
            raise ConflictError("Email already registered")
    if updates.get("password") is not None:
        updates["password_hash"] = hash_password(updates.pop("password"))

    # name/email/password are never nullable; only avatar_url can be cleared.
    updates = {k: v for k, v in updates.items() if v is not None or k == "avatar_url"}

    user = repo.update(user_id, **updates)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise ConflictError("Email already registered") from exc

    if sensitive:
        logger.info("User %s changed %s", user_id, " and ".join(sensitive))
    return user
