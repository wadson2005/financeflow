from tests.conftest import AuthedClient


class TestTenantIsolationAcrossModules:
    """The most critical suite in the project (RNF01/RNF06): two tenants,
    created through the real signup flow, must never see or affect each
    other's data through the API — regardless of knowing a valid resource id."""

    def test_accounts_are_isolated(self, tenant_a: AuthedClient, tenant_b: AuthedClient) -> None:
        created = tenant_a.post("/api/v1/accounts", json={"name": "Conta A"})
        account_id = created.json()["id"]

        patch_resp = tenant_b.patch(f"/api/v1/accounts/{account_id}", json={"name": "x"})

        assert tenant_b.get(f"/api/v1/accounts/{account_id}").status_code == 404
        assert patch_resp.status_code == 404
        assert tenant_b.delete(f"/api/v1/accounts/{account_id}").status_code == 404
        assert tenant_b.get("/api/v1/accounts").json() == []
        assert len(tenant_a.get("/api/v1/accounts").json()) == 1

    def test_categories_are_isolated(self, tenant_a: AuthedClient, tenant_b: AuthedClient) -> None:
        created = tenant_a.post(
            "/api/v1/categories", json={"name": "Categoria A", "type": "expense"}
        )
        category_id = created.json()["id"]

        assert tenant_b.get(f"/api/v1/categories/{category_id}").status_code == 404
        assert tenant_b.get("/api/v1/categories").json() == []

    def test_cost_centers_are_isolated(
        self, tenant_a: AuthedClient, tenant_b: AuthedClient
    ) -> None:
        created = tenant_a.post("/api/v1/cost-centers", json={"name": "Centro A"})
        cost_center_id = created.json()["id"]

        assert tenant_b.get(f"/api/v1/cost-centers/{cost_center_id}").status_code == 404
        assert tenant_b.get("/api/v1/cost-centers").json() == []

    def test_users_are_isolated(self, tenant_a: AuthedClient, tenant_b: AuthedClient) -> None:
        listing = tenant_b.get("/api/v1/users")
        emails = [u["email"] for u in listing.json()]

        assert tenant_a.user["email"] not in emails

    def test_category_parent_cannot_reference_another_tenants_category(
        self, tenant_a: AuthedClient, tenant_b: AuthedClient
    ) -> None:
        created = tenant_a.post(
            "/api/v1/categories", json={"name": "Categoria A", "type": "expense"}
        )
        category_id = created.json()["id"]

        resp = tenant_b.post(
            "/api/v1/categories",
            json={"name": "Sub de B", "type": "expense", "parent_id": category_id},
        )

        assert resp.status_code == 404
