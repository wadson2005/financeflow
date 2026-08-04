from tests.conftest import AuthedClient


class TestAccountsCrud:
    def test_create_and_get(self, admin_client: AuthedClient) -> None:
        create = admin_client.post(
            "/api/v1/accounts",
            json={
                "name": "Conta Corrente",
                "bank_name": "Banco X",
                "type": "checking",
                "initial_balance": "1500.50",
            },
        )
        assert create.status_code == 201
        body = create.json()
        assert body["initial_balance"] == "1500.50"
        assert body["is_active"] is True

        fetched = admin_client.get(f"/api/v1/accounts/{body['id']}")
        assert fetched.status_code == 200
        assert fetched.json()["name"] == "Conta Corrente"

    def test_create_uses_defaults_when_omitted(self, admin_client: AuthedClient) -> None:
        create = admin_client.post("/api/v1/accounts", json={"name": "Carteira"})
        assert create.status_code == 201
        body = create.json()
        assert body["type"] == "checking"
        assert body["initial_balance"] == "0.00"

    def test_update_partial_fields(self, admin_client: AuthedClient) -> None:
        created = admin_client.post("/api/v1/accounts", json={"name": "Conta"}).json()

        updated = admin_client.patch(
            f"/api/v1/accounts/{created['id']}", json={"bank_name": "Novo Banco"}
        )

        assert updated.status_code == 200
        assert updated.json()["bank_name"] == "Novo Banco"
        assert updated.json()["name"] == "Conta"

    def test_deactivate_does_not_hard_delete(self, admin_client: AuthedClient) -> None:
        created = admin_client.post("/api/v1/accounts", json={"name": "Conta"}).json()

        delete_resp = admin_client.delete(f"/api/v1/accounts/{created['id']}")
        assert delete_resp.status_code == 204

        fetched = admin_client.get(f"/api/v1/accounts/{created['id']}")
        assert fetched.status_code == 200
        assert fetched.json()["is_active"] is False

    def test_get_unknown_id_returns_404(self, admin_client: AuthedClient) -> None:
        resp = admin_client.get("/api/v1/accounts/00000000-0000-0000-0000-000000000000")
        assert resp.status_code == 404

    def test_rejects_unknown_fields(self, admin_client: AuthedClient) -> None:
        resp = admin_client.post(
            "/api/v1/accounts", json={"name": "Conta", "tenant_id": "not-allowed"}
        )
        assert resp.status_code == 422
