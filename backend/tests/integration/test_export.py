import io

from openpyxl import load_workbook

from tests.conftest import AuthedClient


def _create_account(client: AuthedClient) -> str:
    return client.post("/api/v1/accounts", json={"name": "Conta"}).json()["id"]


def _create_category(client: AuthedClient, name: str, type_: str) -> str:
    return client.post("/api/v1/categories", json={"name": name, "type": type_}).json()["id"]


class TestExportExcel:
    def test_returns_a_valid_workbook_with_expected_rows(self, admin_client: AuthedClient) -> None:
        account_id = _create_account(admin_client)
        category_id = _create_category(admin_client, "Vendas", "income")
        admin_client.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": account_id,
                "category_id": category_id,
                "type": "income",
                "amount": "100.00",
                "description": "Venda",
                "due_date": "2026-08-01",
                "status": "paid",
            },
        )

        resp = admin_client.get("/api/v1/transactions/export/excel")

        assert resp.status_code == 200
        assert "spreadsheetml" in resp.headers["content-type"]

        workbook = load_workbook(io.BytesIO(resp.content))
        sheet = workbook.active
        rows = list(sheet.iter_rows(values_only=True))

        assert rows[0][1] == "Descrição"
        assert rows[1][1] == "Venda"


class TestExportPdf:
    def test_returns_a_valid_pdf(self, admin_client: AuthedClient) -> None:
        account_id = _create_account(admin_client)
        category_id = _create_category(admin_client, "Vendas", "income")
        admin_client.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": account_id,
                "category_id": category_id,
                "type": "income",
                "amount": "100.00",
                "description": "Venda",
                "due_date": "2026-08-01",
                "status": "paid",
            },
        )

        resp = admin_client.get("/api/v1/transactions/export/pdf")

        assert resp.status_code == 200
        assert resp.headers["content-type"] == "application/pdf"
        assert resp.content.startswith(b"%PDF")

    def test_does_not_crash_on_non_latin1_characters(self, admin_client: AuthedClient) -> None:
        """Regression test: the core PDF font only supports Latin-1, so any
        user-entered text outside that range (em dash, emoji, curly quotes)
        must be sanitized rather than crash the export."""
        account_id = _create_account(admin_client)
        category_id = _create_category(admin_client, "Vendas", "income")
        admin_client.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": account_id,
                "category_id": category_id,
                "type": "income",
                "amount": "10.00",
                "description": "Venda — café ☕ ‘especial’",
                "due_date": "2026-08-01",
                "status": "paid",
            },
        )

        resp = admin_client.get("/api/v1/transactions/export/pdf")

        assert resp.status_code == 200
        assert resp.content.startswith(b"%PDF")
