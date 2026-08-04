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
