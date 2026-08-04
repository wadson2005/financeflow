from tests.conftest import AuthedClient


class TestCostCentersCrud:
    def test_create_and_list(self, admin_client: AuthedClient) -> None:
        resp = admin_client.post("/api/v1/cost-centers", json={"name": "Administrativo"})
        assert resp.status_code == 201

        listing = admin_client.get("/api/v1/cost-centers")
        assert len(listing.json()) == 1

    def test_update_name(self, admin_client: AuthedClient) -> None:
        created = admin_client.post("/api/v1/cost-centers", json={"name": "Comercial"}).json()

        updated = admin_client.patch(
            f"/api/v1/cost-centers/{created['id']}", json={"name": "Vendas"}
        )

        assert updated.status_code == 200
        assert updated.json()["name"] == "Vendas"

    def test_deactivate_does_not_hard_delete(self, admin_client: AuthedClient) -> None:
        created = admin_client.post("/api/v1/cost-centers", json={"name": "Comercial"}).json()

        delete_resp = admin_client.delete(f"/api/v1/cost-centers/{created['id']}")
        assert delete_resp.status_code == 204

        fetched = admin_client.get(f"/api/v1/cost-centers/{created['id']}")
        assert fetched.status_code == 200
        assert fetched.json()["is_active"] is False

    def test_get_unknown_id_returns_404(self, admin_client: AuthedClient) -> None:
        resp = admin_client.get("/api/v1/cost-centers/00000000-0000-0000-0000-000000000000")
        assert resp.status_code == 404
