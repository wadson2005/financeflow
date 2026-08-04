import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_role
from app.db.session import get_db
from app.models.user import User, UserRole
from app.schemas.user import UserAdminUpdate, UserInvite, UserProfileUpdate, UserRead
from app.services import user_service

router = APIRouter(prefix="/users", tags=["users"])

_admin_only = require_role(UserRole.ADMIN)


@router.get("", response_model=list[UserRead])
def list_users(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
) -> list[UserRead]:
    return user_service.list_users(db, current_user.tenant_id)


@router.get("/me", response_model=UserRead)
def get_me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.patch("/me", response_model=UserRead)
def update_me(
    data: UserProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> UserRead:
    return user_service.update_profile(db, current_user.tenant_id, current_user.id, data)


@router.post("/invite", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def invite_user(
    data: UserInvite, db: Session = Depends(get_db), current_user: User = Depends(_admin_only)
) -> UserRead:
    return user_service.invite_user(db, current_user.tenant_id, data)


@router.patch("/{user_id}", response_model=UserRead)
def update_user(
    user_id: uuid.UUID,
    data: UserAdminUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(_admin_only),
) -> UserRead:
    return user_service.update_user_as_admin(db, current_user.tenant_id, user_id, data)
