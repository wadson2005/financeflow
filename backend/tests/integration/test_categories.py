from tests.conftest import AuthedClient


class TestCategoriesCrud:
    def test_create_and_list(self, admin_client: AuthedClient) -> None:
        resp = admin_client.post("/api/v1/categories", json={"name": "Vendas", "type": "income"})
        assert resp.status_code == 201

        listing = admin_client.get("/api/v1/categories")
        assert len(listing.json()) == 1

    def test_subcategory_references_parent(self, admin_client: AuthedClient) -> None:
        parent = admin_client.post(
            "/api/v1/categories", json={"name": "Despesas", "type": "expense"}
        ).json()

        child = admin_client.post(
            "/api/v1/categories",
            json={"name": "Aluguel", "type": "expense", "parent_id": parent["id"]},
        )

        assert child.status_code == 201
        assert child.json()["parent_id"] == parent["id"]

    def test_rejects_nonexistent_parent(self, admin_client: AuthedClient) -> None:
        resp = admin_client.post(
            "/api/v1/categories",
            json={
                "name": "Órfã",
                "type": "expense",
                "parent_id": "00000000-0000-0000-0000-000000000000",
            },
        )
        assert resp.status_code == 404

    def test_rejects_self_as_parent_on_update(self, admin_client: AuthedClient) -> None:
        category = admin_client.post(
            "/api/v1/categories", json={"name": "Vendas", "type": "income"}
        ).json()

        resp = admin_client.patch(
            f"/api/v1/categories/{category['id']}", json={"parent_id": category["id"]}
        )

        assert resp.status_code == 409

    def test_delete_is_soft_and_reversible_via_read(self, admin_client: AuthedClient) -> None:
        """RN05: a category is never physically removed, only inactivated."""
        category = admin_client.post(
            "/api/v1/categories", json={"name": "Vendas", "type": "income"}
        ).json()

        delete_resp = admin_client.delete(f"/api/v1/categories/{category['id']}")
        assert delete_resp.status_code == 204

        fetched = admin_client.get(f"/api/v1/categories/{category['id']}")
        assert fetched.status_code == 200
        assert fetched.json()["is_active"] is False

    def test_category_with_transactions_can_be_deactivated(
        self, admin_client: AuthedClient
    ) -> None:
        """RN05: inactivation is the safe path, so it is always allowed; the
        linked transaction keeps its category reference."""
        account_id = admin_client.post("/api/v1/accounts", json={"name": "Conta"}).json()["id"]
        category = admin_client.post(
            "/api/v1/categories", json={"name": "Aluguel", "type": "expense"}
        ).json()
        tx = admin_client.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": account_id,
                "category_id": category["id"],
                "type": "expense",
                "amount": "100.00",
                "description": "Aluguel",
                "due_date": "2026-08-10",
            },
        ).json()

        assert admin_client.delete(f"/api/v1/categories/{category['id']}").status_code == 204
        assert admin_client.get(f"/api/v1/categories/{category['id']}").json()["is_active"] is False
        assert (
            admin_client.get(f"/api/v1/transactions/{tx['id']}").json()["category_id"]
            == (category["id"])
        )
