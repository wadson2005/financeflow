from fastapi.testclient import TestClient

from tests.conftest import AuthedClient


class TestAdminOnlyUserManagement:
    def test_admin_can_invite(self, admin_client: AuthedClient) -> None:
        resp = admin_client.post(
            "/api/v1/users/invite",
            json={
                "name": "Novo",
                "email": "novo@example.com",
                "password": "senha1234",
                "role": "visualizador",
            },
        )
        assert resp.status_code == 201

    def test_financeiro_cannot_invite(self, financeiro_client: AuthedClient) -> None:
        resp = financeiro_client.post(
            "/api/v1/users/invite",
            json={
                "name": "Novo",
                "email": "novo@example.com",
                "password": "senha1234",
                "role": "visualizador",
            },
        )
        assert resp.status_code == 403

    def test_visualizador_cannot_invite(self, visualizador_client: AuthedClient) -> None:
        resp = visualizador_client.post(
            "/api/v1/users/invite",
            json={
                "name": "Novo",
                "email": "novo@example.com",
                "password": "senha1234",
                "role": "visualizador",
            },
        )
        assert resp.status_code == 403

    def test_financeiro_cannot_patch_other_users(self, financeiro_client: AuthedClient) -> None:
        own_id = financeiro_client.user["id"]
        resp = financeiro_client.patch(f"/api/v1/users/{own_id}", json={"is_active": False})
        assert resp.status_code == 403


class TestReadVsWriteAcrossRoles:
    """Accounts stand in for every financial-data module: admin and
    financeiro can write, visualizador is read-only everywhere (RN08)."""

    def test_admin_can_read_and_write_accounts(self, admin_client: AuthedClient) -> None:
        create = admin_client.post("/api/v1/accounts", json={"name": "Conta"})
        assert create.status_code == 201

        listing = admin_client.get("/api/v1/accounts")
        assert listing.status_code == 200
        assert len(listing.json()) == 1

    def test_financeiro_can_read_and_write_accounts(self, financeiro_client: AuthedClient) -> None:
        create = financeiro_client.post("/api/v1/accounts", json={"name": "Conta"})
        assert create.status_code == 201

        listing = financeiro_client.get("/api/v1/accounts")
        assert listing.status_code == 200

    def test_visualizador_can_read_but_not_write_accounts(
        self, admin_client: AuthedClient, visualizador_client: AuthedClient
    ) -> None:
        admin_client.post("/api/v1/accounts", json={"name": "Conta"})

        listing = visualizador_client.get("/api/v1/accounts")
        assert listing.status_code == 200
        assert len(listing.json()) == 1

        create = visualizador_client.post("/api/v1/accounts", json={"name": "Outra"})
        assert create.status_code == 403

        account_id = listing.json()[0]["id"]
        update = visualizador_client.patch(
            f"/api/v1/accounts/{account_id}", json={"name": "Hackeado"}
        )
        assert update.status_code == 403

        delete = visualizador_client.delete(f"/api/v1/accounts/{account_id}")
        assert delete.status_code == 403

    def test_unauthenticated_request_is_rejected(self, client: TestClient) -> None:
        resp = client.get("/api/v1/accounts")
        assert resp.status_code == 401
