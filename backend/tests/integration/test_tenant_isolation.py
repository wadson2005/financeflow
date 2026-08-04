from decimal import Decimal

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

    def test_transactions_are_isolated(
        self, tenant_a: AuthedClient, tenant_b: AuthedClient
    ) -> None:
        account_id = tenant_a.post("/api/v1/accounts", json={"name": "Conta A"}).json()["id"]
        category_id = tenant_a.post(
            "/api/v1/categories", json={"name": "Vendas A", "type": "income"}
        ).json()["id"]
        transaction_id = tenant_a.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": account_id,
                "category_id": category_id,
                "type": "income",
                "amount": "100.00",
                "description": "Venda A",
                "due_date": "2026-08-10",
            },
        ).json()["id"]

        assert tenant_b.get(f"/api/v1/transactions/{transaction_id}").status_code == 404
        assert tenant_b.get("/api/v1/transactions").json()["items"] == []

    def test_transaction_cannot_reference_another_tenants_account_or_category(
        self, tenant_a: AuthedClient, tenant_b: AuthedClient
    ) -> None:
        account_id = tenant_a.post("/api/v1/accounts", json={"name": "Conta A"}).json()["id"]
        category_id = tenant_a.post(
            "/api/v1/categories", json={"name": "Vendas A", "type": "income"}
        ).json()["id"]
        own_account_id = tenant_b.post("/api/v1/accounts", json={"name": "Conta B"}).json()["id"]
        own_category_id = tenant_b.post(
            "/api/v1/categories", json={"name": "Vendas B", "type": "income"}
        ).json()["id"]

        cross_account = tenant_b.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": account_id,
                "category_id": own_category_id,
                "type": "income",
                "amount": "10.00",
                "description": "Tentativa",
                "due_date": "2026-08-10",
            },
        )
        cross_category = tenant_b.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": own_account_id,
                "category_id": category_id,
                "type": "income",
                "amount": "10.00",
                "description": "Tentativa",
                "due_date": "2026-08-10",
            },
        )

        assert cross_account.status_code == 404
        assert cross_category.status_code == 404

    def test_dashboard_does_not_mix_tenants(
        self, tenant_a: AuthedClient, tenant_b: AuthedClient
    ) -> None:
        account_id = tenant_a.post(
            "/api/v1/accounts", json={"name": "Conta A", "initial_balance": "1000.00"}
        ).json()["id"]
        category_id = tenant_a.post(
            "/api/v1/categories", json={"name": "Vendas A", "type": "income"}
        ).json()["id"]
        tenant_a.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": account_id,
                "category_id": category_id,
                "type": "income",
                "amount": "500.00",
                "description": "Venda A",
                "due_date": "2026-08-10",
                "status": "paid",
            },
        )

        summary_b = tenant_b.get("/api/v1/dashboard/summary").json()

        assert Decimal(summary_b["balance"]) == Decimal("0")
        assert Decimal(summary_b["income"]) == Decimal("0")

    def test_alerts_do_not_leak_across_tenants(
        self, tenant_a: AuthedClient, tenant_b: AuthedClient
    ) -> None:
        account_id = tenant_a.post("/api/v1/accounts", json={"name": "Conta A"}).json()["id"]
        category_id = tenant_a.post(
            "/api/v1/categories", json={"name": "Aluguel A", "type": "expense"}
        ).json()["id"]
        tenant_a.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": account_id,
                "category_id": category_id,
                "type": "expense",
                "amount": "100.00",
                "description": "Vencido A",
                "due_date": "2020-01-01",
            },
        )

        assert any(a["type"] == "overdue" for a in tenant_a.get("/api/v1/alerts").json())
        assert tenant_b.get("/api/v1/alerts").json() == []

    def test_insights_do_not_mix_tenants(
        self, tenant_a: AuthedClient, tenant_b: AuthedClient
    ) -> None:
        account_id = tenant_a.post("/api/v1/accounts", json={"name": "Conta A"}).json()["id"]
        category_id = tenant_a.post(
            "/api/v1/categories", json={"name": "Vendas A", "type": "income"}
        ).json()["id"]
        tenant_a.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": account_id,
                "category_id": category_id,
                "type": "income",
                "amount": "500.00",
                "description": "Venda A",
                "due_date": "2026-08-10",
                "status": "paid",
                "counterparty": "Cliente A",
            },
        )

        insights_b = tenant_b.get(
            "/api/v1/dashboard/insights",
            params={"date_from": "2026-08-01", "date_to": "2026-08-31"},
        ).json()

        assert insights_b["top_client"] is None
