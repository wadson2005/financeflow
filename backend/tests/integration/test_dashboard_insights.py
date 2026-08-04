from decimal import Decimal

from tests.conftest import AuthedClient


def _create_account(client: AuthedClient) -> str:
    return client.post("/api/v1/accounts", json={"name": "Conta"}).json()["id"]


def _create_category(client: AuthedClient, name: str, type_: str) -> str:
    return client.post("/api/v1/categories", json={"name": name, "type": type_}).json()["id"]


def _paid_transaction(
    client: AuthedClient,
    *,
    account_id: str,
    category_id: str,
    type_: str,
    amount: str,
    due_date: str,
    description: str = "x",
    counterparty: str | None = None,
) -> None:
    payload = {
        "bank_account_id": account_id,
        "category_id": category_id,
        "type": type_,
        "amount": amount,
        "description": description,
        "due_date": due_date,
        "status": "paid",
    }
    if counterparty is not None:
        payload["counterparty"] = counterparty
    client.post("/api/v1/transactions", json=payload)


class TestDashboardInsights:
    def test_income_change_pct_vs_previous_period(self, admin_client: AuthedClient) -> None:
        account_id = _create_account(admin_client)
        category_id = _create_category(admin_client, "Vendas", "income")

        # Previous period (July): 100. Current period (August): 150 → +50%.
        _paid_transaction(
            admin_client,
            account_id=account_id,
            category_id=category_id,
            type_="income",
            amount="100.00",
            due_date="2026-07-15",
        )
        _paid_transaction(
            admin_client,
            account_id=account_id,
            category_id=category_id,
            type_="income",
            amount="150.00",
            due_date="2026-08-15",
        )

        resp = admin_client.get(
            "/api/v1/dashboard/insights",
            params={"date_from": "2026-08-01", "date_to": "2026-08-31"},
        )
        body = resp.json()

        assert Decimal(body["income_change_pct"]) == Decimal("50.00")

    def test_change_pct_is_none_without_previous_period_data(
        self, admin_client: AuthedClient
    ) -> None:
        account_id = _create_account(admin_client)
        category_id = _create_category(admin_client, "Vendas", "income")
        _paid_transaction(
            admin_client,
            account_id=account_id,
            category_id=category_id,
            type_="income",
            amount="100.00",
            due_date="2026-08-15",
        )

        resp = admin_client.get(
            "/api/v1/dashboard/insights",
            params={"date_from": "2026-08-01", "date_to": "2026-08-31"},
        )

        assert resp.json()["income_change_pct"] is None

    def test_top_expense_category(self, admin_client: AuthedClient) -> None:
        account_id = _create_account(admin_client)
        rent_id = _create_category(admin_client, "Aluguel", "expense")
        internet_id = _create_category(admin_client, "Internet", "expense")

        _paid_transaction(
            admin_client,
            account_id=account_id,
            category_id=rent_id,
            type_="expense",
            amount="1000.00",
            due_date="2026-08-05",
        )
        _paid_transaction(
            admin_client,
            account_id=account_id,
            category_id=internet_id,
            type_="expense",
            amount="100.00",
            due_date="2026-08-06",
        )

        resp = admin_client.get(
            "/api/v1/dashboard/insights",
            params={"date_from": "2026-08-01", "date_to": "2026-08-31"},
        )
        top = resp.json()["top_expense_category"]

        assert top["name"] == "Aluguel"
        assert Decimal(top["total"]) == Decimal("1000.00")

    def test_top_client_and_supplier(self, admin_client: AuthedClient) -> None:
        account_id = _create_account(admin_client)
        income_id = _create_category(admin_client, "Vendas", "income")
        expense_id = _create_category(admin_client, "Fornecedores", "expense")

        _paid_transaction(
            admin_client,
            account_id=account_id,
            category_id=income_id,
            type_="income",
            amount="500.00",
            due_date="2026-08-05",
            counterparty="Cliente A",
        )
        _paid_transaction(
            admin_client,
            account_id=account_id,
            category_id=income_id,
            type_="income",
            amount="200.00",
            due_date="2026-08-06",
            counterparty="Cliente B",
        )
        _paid_transaction(
            admin_client,
            account_id=account_id,
            category_id=expense_id,
            type_="expense",
            amount="300.00",
            due_date="2026-08-07",
            counterparty="Fornecedor X",
        )

        resp = admin_client.get(
            "/api/v1/dashboard/insights",
            params={"date_from": "2026-08-01", "date_to": "2026-08-31"},
        )
        body = resp.json()

        assert body["top_client"]["name"] == "Cliente A"
        assert body["top_supplier"]["name"] == "Fornecedor X"
