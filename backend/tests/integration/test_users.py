from tests.conftest import AuthedClient


class TestUserProfile:
    def test_get_me_returns_current_user(self, admin_client: AuthedClient) -> None:
        resp = admin_client.get("/api/v1/users/me")
        assert resp.status_code == 200
        assert resp.json()["email"] == "admin@example.com"

    def test_update_me_changes_name(self, admin_client: AuthedClient) -> None:
        resp = admin_client.patch("/api/v1/users/me", json={"name": "Novo Nome"})
        assert resp.status_code == 200
        assert resp.json()["name"] == "Novo Nome"

    def test_update_me_can_change_password(self, admin_client: AuthedClient) -> None:
        resp = admin_client.patch(
            "/api/v1/users/me",
            json={"password": "nova-senha-123", "current_password": "senha1234"},
        )
        assert resp.status_code == 200

        login_resp = admin_client.client.post(
            "/api/v1/auth/login",
            json={"email": "admin@example.com", "password": "nova-senha-123"},
        )
        assert login_resp.status_code == 200

    def test_password_change_requires_current_password(self, admin_client: AuthedClient) -> None:
        missing = admin_client.patch("/api/v1/users/me", json={"password": "nova-senha-123"})
        assert missing.status_code == 400

        wrong = admin_client.patch(
            "/api/v1/users/me",
            json={"password": "nova-senha-123", "current_password": "errada123"},
        )
        assert wrong.status_code == 400

        # The old password still works: nothing was changed.
        login_resp = admin_client.client.post(
            "/api/v1/auth/login", json={"email": "admin@example.com", "password": "senha1234"}
        )
        assert login_resp.status_code == 200

    def test_update_me_can_change_email(self, admin_client: AuthedClient) -> None:
        resp = admin_client.patch(
            "/api/v1/users/me",
            json={"email": "novo@example.com", "current_password": "senha1234"},
        )
        assert resp.status_code == 200
        assert resp.json()["email"] == "novo@example.com"

        login_resp = admin_client.client.post(
            "/api/v1/auth/login", json={"email": "novo@example.com", "password": "senha1234"}
        )
        assert login_resp.status_code == 200

    def test_email_change_requires_current_password(self, admin_client: AuthedClient) -> None:
        resp = admin_client.patch("/api/v1/users/me", json={"email": "novo@example.com"})
        assert resp.status_code == 400

    def test_same_email_does_not_require_current_password(self, admin_client: AuthedClient) -> None:
        resp = admin_client.patch(
            "/api/v1/users/me", json={"name": "Outro", "email": "admin@example.com"}
        )
        assert resp.status_code == 200

    def test_email_change_rejects_email_in_use(
        self, admin_client: AuthedClient, tenant_b: AuthedClient
    ) -> None:
        resp = admin_client.patch(
            "/api/v1/users/me",
            json={"email": "admin.b@example.com", "current_password": "senha1234"},
        )
        assert resp.status_code == 409

    def test_avatar_can_be_set_and_cleared(self, admin_client: AuthedClient) -> None:
        url = "https://example.com/avatar.png"
        resp = admin_client.patch("/api/v1/users/me", json={"avatar_url": url})
        assert resp.json()["avatar_url"] == url

        resp = admin_client.patch("/api/v1/users/me", json={"avatar_url": None})
        assert resp.json()["avatar_url"] is None


class TestUserInviteAndAdmin:
    def test_invite_rejects_duplicate_email(self, admin_client: AuthedClient) -> None:
        payload = {
            "name": "Duplicado",
            "email": "admin@example.com",
            "password": "senha1234",
            "role": "visualizador",
        }
        resp = admin_client.post("/api/v1/users/invite", json=payload)
        assert resp.status_code == 409

    def test_admin_can_deactivate_another_user(self, admin_client: AuthedClient) -> None:
        invited = admin_client.post(
            "/api/v1/users/invite",
            json={
                "name": "Financeiro",
                "email": "financeiro@example.com",
                "password": "senha1234",
                "role": "financeiro",
            },
        ).json()

        resp = admin_client.patch(f"/api/v1/users/{invited['id']}", json={"is_active": False})

        assert resp.status_code == 200
        assert resp.json()["is_active"] is False

    def test_admin_can_change_another_users_role(self, admin_client: AuthedClient) -> None:
        invited = admin_client.post(
            "/api/v1/users/invite",
            json={
                "name": "Visualizador",
                "email": "visualizador@example.com",
                "password": "senha1234",
                "role": "visualizador",
            },
        ).json()

        resp = admin_client.patch(f"/api/v1/users/{invited['id']}", json={"role": "financeiro"})

        assert resp.status_code == 200
        assert resp.json()["role"] == "financeiro"

    def test_update_unknown_user_returns_404(self, admin_client: AuthedClient) -> None:
        resp = admin_client.patch(
            "/api/v1/users/00000000-0000-0000-0000-000000000000", json={"is_active": False}
        )
        assert resp.status_code == 404

    def test_list_includes_invited_users(self, admin_client: AuthedClient) -> None:
        admin_client.post(
            "/api/v1/users/invite",
            json={
                "name": "Financeiro",
                "email": "financeiro@example.com",
                "password": "senha1234",
                "role": "financeiro",
            },
        )

        listing = admin_client.get("/api/v1/users")
        emails = {u["email"] for u in listing.json()}

        assert {"admin@example.com", "financeiro@example.com"} == emails
