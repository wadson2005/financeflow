from sqlalchemy.orm import Session

from app.repositories.cost_center_repository import CostCenterRepository
from app.repositories.tenant_repository import TenantRepository


class TestBaseTenantRepositoryIsolation:
    """Exercises BaseTenantRepository directly against the database,
    bypassing the API entirely — this proves isolation is a property of the
    repository layer itself, not an accident of how routers happen to call it."""

    def test_get_never_returns_another_tenants_record(self, db_session: Session) -> None:
        tenants = TenantRepository(db_session)
        tenant_a = tenants.create(name="Tenant A")
        tenant_b = tenants.create(name="Tenant B")
        db_session.commit()

        record = CostCenterRepository(db_session, tenant_a.id).create(name="Marketing")
        db_session.commit()

        repo_b = CostCenterRepository(db_session, tenant_b.id)
        assert repo_b.get(record.id) is None

        repo_a = CostCenterRepository(db_session, tenant_a.id)
        assert repo_a.get(record.id) is not None

    def test_list_never_leaks_another_tenants_records(self, db_session: Session) -> None:
        tenants = TenantRepository(db_session)
        tenant_a = tenants.create(name="Tenant A")
        tenant_b = tenants.create(name="Tenant B")
        db_session.commit()

        CostCenterRepository(db_session, tenant_a.id).create(name="Marketing")
        CostCenterRepository(db_session, tenant_a.id).create(name="Vendas")
        db_session.commit()

        assert CostCenterRepository(db_session, tenant_b.id).list() == []
        assert len(CostCenterRepository(db_session, tenant_a.id).list()) == 2

    def test_update_cannot_reach_another_tenants_record(self, db_session: Session) -> None:
        tenants = TenantRepository(db_session)
        tenant_a = tenants.create(name="Tenant A")
        tenant_b = tenants.create(name="Tenant B")
        db_session.commit()

        record = CostCenterRepository(db_session, tenant_a.id).create(name="Marketing")
        db_session.commit()

        result = CostCenterRepository(db_session, tenant_b.id).update(record.id, name="Hijacked")
        assert result is None

        untouched = CostCenterRepository(db_session, tenant_a.id).get(record.id)
        assert untouched is not None
        assert untouched.name == "Marketing"

    def test_delete_cannot_reach_another_tenants_record(self, db_session: Session) -> None:
        tenants = TenantRepository(db_session)
        tenant_a = tenants.create(name="Tenant A")
        tenant_b = tenants.create(name="Tenant B")
        db_session.commit()

        record = CostCenterRepository(db_session, tenant_a.id).create(name="Marketing")
        db_session.commit()

        assert CostCenterRepository(db_session, tenant_b.id).delete(record.id) is False
        assert CostCenterRepository(db_session, tenant_a.id).get(record.id) is not None

    def test_create_ignores_tenant_id_passed_in_data(self, db_session: Session) -> None:
        tenants = TenantRepository(db_session)
        tenant_a = tenants.create(name="Tenant A")
        tenant_b = tenants.create(name="Tenant B")
        db_session.commit()

        record = CostCenterRepository(db_session, tenant_a.id).create(
            name="Marketing", tenant_id=tenant_b.id
        )
        db_session.commit()

        assert record.tenant_id == tenant_a.id
