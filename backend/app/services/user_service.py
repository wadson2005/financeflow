import uuid

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.errors import ConflictError, NotFoundError
from app.models.user import User
from app.repositories.user_repository import UserRepository, find_user_by_email_across_tenants
from app.schemas.user import UserAdminUpdate, UserInvite, UserProfileUpdate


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
    updates = data.model_dump(exclude_unset=True)
    if "password" in updates:
        updates["password_hash"] = hash_password(updates.pop("password"))

    user = UserRepository(db, tenant_id).update(user_id, **updates)
    if user is None:
        raise NotFoundError("User not found")
    db.commit()
    return user
