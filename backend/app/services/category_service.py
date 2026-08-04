import uuid

from sqlalchemy.orm import Session

from app.errors import ConflictError, NotFoundError
from app.models.category import Category
from app.repositories.category_repository import CategoryRepository
from app.schemas.category import CategoryCreate, CategoryUpdate


def list_categories(db: Session, tenant_id: uuid.UUID) -> list[Category]:
    return CategoryRepository(db, tenant_id).list(limit=200)


def get_category(db: Session, tenant_id: uuid.UUID, category_id: uuid.UUID) -> Category:
    category = CategoryRepository(db, tenant_id).get(category_id)
    if category is None:
        raise NotFoundError("Category not found")
    return category


def create_category(db: Session, tenant_id: uuid.UUID, data: CategoryCreate) -> Category:
    payload = data.model_dump()
    _validate_parent(db, tenant_id, parent_id=payload.get("parent_id"))

    category = CategoryRepository(db, tenant_id).create(**payload)
    db.commit()
    return category


def update_category(
    db: Session, tenant_id: uuid.UUID, category_id: uuid.UUID, data: CategoryUpdate
) -> Category:
    updates = data.model_dump(exclude_unset=True)
    if "parent_id" in updates:
        _validate_parent(db, tenant_id, parent_id=updates["parent_id"], self_id=category_id)

    category = CategoryRepository(db, tenant_id).update(category_id, **updates)
    if category is None:
        raise NotFoundError("Category not found")
    db.commit()
    return category


def deactivate_category(db: Session, tenant_id: uuid.UUID, category_id: uuid.UUID) -> None:
    """RN05: categories are never hard-deleted, only inactivated — and only
    when they have no linked transactions."""
    if _has_linked_transactions(category_id):
        raise ConflictError("Category has linked transactions and cannot be deactivated")

    category = CategoryRepository(db, tenant_id).update(category_id, is_active=False)
    if category is None:
        raise NotFoundError("Category not found")
    db.commit()


def _validate_parent(
    db: Session,
    tenant_id: uuid.UUID,
    *,
    parent_id: uuid.UUID | None,
    self_id: uuid.UUID | None = None,
) -> None:
    if parent_id is None:
        return
    if parent_id == self_id:
        raise ConflictError("A category cannot be its own parent")
    # Resolved through the tenant-scoped repository, never a raw session
    # lookup, so a parent_id from another tenant is treated as not found.
    if CategoryRepository(db, tenant_id).get(parent_id) is None:
        raise NotFoundError("Parent category not found")


def _has_linked_transactions(category_id: uuid.UUID) -> bool:
    # TODO Fase 2: check the transactions table once it exists.
    return False
