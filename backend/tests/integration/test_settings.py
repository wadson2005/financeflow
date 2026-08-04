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
