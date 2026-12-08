from tests.conftest import AuthedClient


class TestAlertSettings:
    def test_defaults_are_disabled(self, admin_client: AuthedClient) -> None:
        resp = admin_client.get("/api/v1/settings/alerts")
        assert resp.status_code == 200
        body = resp.json()
        assert body["alert_email_enabled"] is False
        assert body["alert_notify_email"] is None

    def test_admin_can_update(self, admin_client: AuthedClient) -> None:
        resp = admin_client.patch(
            "/api/v1/settings/alerts",
            json={"alert_email_enabled": True, "alert_notify_email": "financeiro@example.com"},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["alert_email_enabled"] is True
        assert body["alert_notify_email"] == "financeiro@example.com"

    def test_financeiro_cannot_view_or_update(self, financeiro_client: AuthedClient) -> None:
        assert financeiro_client.get("/api/v1/settings/alerts").status_code == 403
        assert (
            financeiro_client.patch(
                "/api/v1/settings/alerts", json={"alert_email_enabled": True}
            ).status_code
            == 403
        )

    def test_visualizador_cannot_view_or_update(self, visualizador_client: AuthedClient) -> None:
        assert visualizador_client.get("/api/v1/settings/alerts").status_code == 403


class TestCompanySettings:
    def test_defaults_come_from_signup(self, admin_client: AuthedClient) -> None:
        resp = admin_client.get("/api/v1/settings/company")
        assert resp.status_code == 200
        assert resp.json() == {
            "name": "Empresa Principal",
            "currency": "BRL",
            "fiscal_year_start_month": 1,
        }

    def test_admin_can_update(self, admin_client: AuthedClient) -> None:
        resp = admin_client.patch(
            "/api/v1/settings/company",
            json={"name": "Nova Razão", "currency": "USD", "fiscal_year_start_month": 4},
        )
        assert resp.status_code == 200
        assert resp.json() == {
            "name": "Nova Razão",
            "currency": "USD",
            "fiscal_year_start_month": 4,
        }
        assert admin_client.get("/api/v1/settings/company").json()["name"] == "Nova Razão"

    def test_rejects_invalid_values(self, admin_client: AuthedClient) -> None:
        for payload in (
            {"currency": "XYZ"},
            {"fiscal_year_start_month": 0},
            {"fiscal_year_start_month": 13},
            {"name": ""},
        ):
            resp = admin_client.patch("/api/v1/settings/company", json=payload)
            assert resp.status_code == 422, payload

    def test_every_role_can_view(
        self, financeiro_client: AuthedClient, visualizador_client: AuthedClient
    ) -> None:
        assert financeiro_client.get("/api/v1/settings/company").status_code == 200
        assert visualizador_client.get("/api/v1/settings/company").status_code == 200

    def test_only_admin_can_update(
        self, financeiro_client: AuthedClient, visualizador_client: AuthedClient
    ) -> None:
        for client in (financeiro_client, visualizador_client):
            resp = client.patch("/api/v1/settings/company", json={"name": "Hack"})
            assert resp.status_code == 403

    def test_is_tenant_scoped(self, tenant_a: AuthedClient, tenant_b: AuthedClient) -> None:
        tenant_a.patch("/api/v1/settings/company", json={"name": "Só A"})
        assert tenant_b.get("/api/v1/settings/company").json()["name"] == "Empresa B"
