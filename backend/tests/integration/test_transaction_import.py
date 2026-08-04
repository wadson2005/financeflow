from tests.conftest import AuthedClient


def _create_account(client: AuthedClient) -> str:
    return client.post("/api/v1/accounts", json={"name": "Conta"}).json()["id"]


def _create_category(client: AuthedClient, name: str, type_: str) -> str:
    return client.post("/api/v1/categories", json={"name": name, "type": type_}).json()["id"]


class TestTransactionImport:
    def test_imports_valid_rows_and_reports_errors_for_invalid_ones(
        self, admin_client: AuthedClient
    ) -> None:
        account_id = _create_account(admin_client)
        category_id = _create_category(admin_client, "Vendas", "income")

        resp = admin_client.post(
            "/api/v1/transactions/import",
            json={
                "transactions": [
                    {
                        "bank_account_id": account_id,
                        "category_id": category_id,
                        "type": "income",
                        "amount": "100.00",
                        "description": "Venda 1",
                        "due_date": "2026-08-01",
                    },
                    {
                        "bank_account_id": account_id,
                        "category_id": category_id,
                        "type": "income",
                        "amount": "200.00",
                        "description": "Venda 2",
                        "due_date": "2026-08-02",
                    },
                    {
                        "bank_account_id": "00000000-0000-0000-0000-000000000000",
                        "category_id": category_id,
                        "type": "income",
                        "amount": "50.00",
                        "description": "Conta inexistente",
                        "due_date": "2026-08-03",
                    },
                ]
            },
        )

        assert resp.status_code == 201
        body = resp.json()
        assert body["created"] == 2
        assert len(body["errors"]) == 1
        assert body["errors"][0]["index"] == 2

        listing = admin_client.get("/api/v1/transactions").json()
        assert listing["total"] == 2

    def test_valid_rows_are_committed_even_when_others_fail(
        self, admin_client: AuthedClient
    ) -> None:
        account_id = _create_account(admin_client)
        income_id = _create_category(admin_client, "Vendas", "income")
        expense_id = _create_category(admin_client, "Aluguel", "expense")

        resp = admin_client.post(
            "/api/v1/transactions/import",
            json={
                "transactions": [
                    {
                        "bank_account_id": account_id,
                        "category_id": income_id,
                        "type": "expense",  # mismatched type/category -> error
                        "amount": "10.00",
                        "description": "Tipo errado",
                        "due_date": "2026-08-01",
                    },
                    {
                        "bank_account_id": account_id,
                        "category_id": expense_id,
                        "type": "expense",
                        "amount": "10.00",
                        "description": "Válida",
                        "due_date": "2026-08-02",
                    },
                ]
            },
        )

        body = resp.json()
        assert body["created"] == 1
        assert body["errors"][0]["index"] == 0

    def test_rejects_empty_batch(self, admin_client: AuthedClient) -> None:
        resp = admin_client.post("/api/v1/transactions/import", json={"transactions": []})
        assert resp.status_code == 422

    def test_visualizador_cannot_import(self, visualizador_client: AuthedClient) -> None:
        resp = visualizador_client.post(
            "/api/v1/transactions/import",
            json={
                "transactions": [
                    {
                        "bank_account_id": "00000000-0000-0000-0000-000000000000",
                        "category_id": "00000000-0000-0000-0000-000000000000",
                        "type": "income",
                        "amount": "10.00",
                        "description": "x",
                        "due_date": "2026-08-01",
                    }
                ]
            },
        )
        assert resp.status_code == 403
