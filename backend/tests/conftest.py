from collections.abc import Generator
from dataclasses import dataclass
from typing import Any

import pytest
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.db.session import get_db
from app.main import app

DEFAULT_PASSWORD = "senha1234"


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    # A single shared connection (StaticPool) is required here: FastAPI runs
    # sync path operations in a worker thread, and a plain sqlite:// engine
    # hands out a different in-memory database per thread otherwise.
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    testing_session_local = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    session = testing_session_local()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    def _override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@dataclass
class AuthedClient:
    """A TestClient bound to one authenticated user, for terser test bodies."""

    client: TestClient
    token: str
    user: dict[str, Any]

    @property
    def headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.token}"}

    def get(self, url: str, **kwargs: Any) -> Response:
        return self.client.get(url, headers=self.headers, **kwargs)

    def post(self, url: str, **kwargs: Any) -> Response:
        return self.client.post(url, headers=self.headers, **kwargs)

    def patch(self, url: str, **kwargs: Any) -> Response:
        return self.client.patch(url, headers=self.headers, **kwargs)

    def delete(self, url: str, **kwargs: Any) -> Response:
        return self.client.delete(url, headers=self.headers, **kwargs)


def signup(
    client: TestClient, *, company_name: str, email: str, password: str = DEFAULT_PASSWORD
) -> AuthedClient:
    resp = client.post(
        "/api/v1/auth/signup",
        json={
            "company_name": company_name,
            "admin_name": "Admin",
            "email": email,
            "password": password,
        },
    )
    assert resp.status_code == 201, resp.text
    body = resp.json()
    return AuthedClient(client=client, token=body["access_token"], user=body["user"])


def login(client: TestClient, *, email: str, password: str = DEFAULT_PASSWORD) -> AuthedClient:
    resp = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    body = resp.json()
    return AuthedClient(client=client, token=body["access_token"], user=body["user"])


def invite(
    admin: AuthedClient, *, name: str, email: str, role: str, password: str = DEFAULT_PASSWORD
) -> dict[str, Any]:
    resp = admin.post(
        "/api/v1/users/invite",
        json={"name": name, "email": email, "password": password, "role": role},
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


@pytest.fixture()
def admin_client(client: TestClient) -> AuthedClient:
    return signup(client, company_name="Empresa Principal", email="admin@example.com")


@pytest.fixture()
def tenant_a(client: TestClient) -> AuthedClient:
    return signup(client, company_name="Empresa A", email="admin.a@example.com")


@pytest.fixture()
def tenant_b(client: TestClient) -> AuthedClient:
    return signup(client, company_name="Empresa B", email="admin.b@example.com")


@pytest.fixture()
def financeiro_client(client: TestClient, admin_client: AuthedClient) -> AuthedClient:
    invite(admin_client, name="Financeiro", email="financeiro@example.com", role="financeiro")
    return login(client, email="financeiro@example.com")


@pytest.fixture()
def visualizador_client(client: TestClient, admin_client: AuthedClient) -> AuthedClient:
    invite(admin_client, name="Visualizador", email="visualizador@example.com", role="visualizador")
    return login(client, email="visualizador@example.com")
