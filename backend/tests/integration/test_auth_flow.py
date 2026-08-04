from fastapi.testclient import TestClient

from tests.conftest import DEFAULT_PASSWORD


class TestSignup:
    def test_creates_tenant_with_admin_user(self, client: TestClient) -> None:
        resp = client.post(
            "/api/v1/auth/signup",
            json={
                "company_name": "Empresa Teste",
                "admin_name": "Alice",
                "email": "alice@example.com",
                "password": DEFAULT_PASSWORD,
            },
        )

        assert resp.status_code == 201, resp.text
        body = resp.json()
        assert body["user"]["role"] == "admin"
        assert body["user"]["email"] == "alice@example.com"
        assert body["access_token"]
        assert body["refresh_token"]

    def test_rejects_duplicate_email(self, client: TestClient) -> None:
        payload = {
            "company_name": "Empresa Teste",
            "admin_name": "Alice",
            "email": "alice@example.com",
            "password": DEFAULT_PASSWORD,
        }
        first = client.post("/api/v1/auth/signup", json=payload)
        assert first.status_code == 201

        second = client.post(
            "/api/v1/auth/signup", json={**payload, "company_name": "Outra Empresa"}
        )
        assert second.status_code == 409


class TestLogin:
    def test_succeeds_with_correct_credentials(self, client: TestClient) -> None:
        client.post(
            "/api/v1/auth/signup",
            json={
                "company_name": "Empresa Teste",
                "admin_name": "Alice",
                "email": "alice@example.com",
                "password": DEFAULT_PASSWORD,
            },
        )

        resp = client.post(
            "/api/v1/auth/login", json={"email": "alice@example.com", "password": DEFAULT_PASSWORD}
        )

        assert resp.status_code == 200

    def test_fails_with_wrong_password(self, client: TestClient) -> None:
        client.post(
            "/api/v1/auth/signup",
            json={
                "company_name": "Empresa Teste",
                "admin_name": "Alice",
                "email": "alice@example.com",
                "password": DEFAULT_PASSWORD,
            },
        )

        resp = client.post(
            "/api/v1/auth/login", json={"email": "alice@example.com", "password": "wrong"}
        )

        assert resp.status_code == 401

    def test_fails_with_unknown_email(self, client: TestClient) -> None:
        resp = client.post(
            "/api/v1/auth/login",
            json={"email": "nobody@example.com", "password": DEFAULT_PASSWORD},
        )

        assert resp.status_code == 401


class TestRefresh:
    def test_rotates_and_issues_a_new_pair(self, client: TestClient) -> None:
        signup_resp = client.post(
            "/api/v1/auth/signup",
            json={
                "company_name": "Empresa Teste",
                "admin_name": "Alice",
                "email": "alice@example.com",
                "password": DEFAULT_PASSWORD,
            },
        )
        original_refresh = signup_resp.json()["refresh_token"]

        resp = client.post("/api/v1/auth/refresh", json={"refresh_token": original_refresh})

        assert resp.status_code == 200
        assert resp.json()["refresh_token"] != original_refresh

    def test_rejects_reuse_of_a_rotated_token(self, client: TestClient) -> None:
        signup_resp = client.post(
            "/api/v1/auth/signup",
            json={
                "company_name": "Empresa Teste",
                "admin_name": "Alice",
                "email": "alice@example.com",
                "password": DEFAULT_PASSWORD,
            },
        )
        original_refresh = signup_resp.json()["refresh_token"]
        client.post("/api/v1/auth/refresh", json={"refresh_token": original_refresh})

        replay = client.post("/api/v1/auth/refresh", json={"refresh_token": original_refresh})

        assert replay.status_code == 401

    def test_rejects_garbage_token(self, client: TestClient) -> None:
        resp = client.post("/api/v1/auth/refresh", json={"refresh_token": "not-a-real-token"})
        assert resp.status_code == 401


class TestLogout:
    def test_revokes_the_refresh_token(self, client: TestClient) -> None:
        signup_resp = client.post(
            "/api/v1/auth/signup",
            json={
                "company_name": "Empresa Teste",
                "admin_name": "Alice",
                "email": "alice@example.com",
                "password": DEFAULT_PASSWORD,
            },
        )
        refresh_token = signup_resp.json()["refresh_token"]

        logout_resp = client.post("/api/v1/auth/logout", json={"refresh_token": refresh_token})
        assert logout_resp.status_code == 204

        reuse_resp = client.post("/api/v1/auth/refresh", json={"refresh_token": refresh_token})
        assert reuse_resp.status_code == 401
