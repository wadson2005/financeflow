from decimal import Decimal

from tests.conftest import AuthedClient


def _create_account(client: AuthedClient, initial_balance: str = "0") -> str:
    return client.post(
        "/api/v1/accounts", json={"name": "Conta", "initial_balance": initial_balance}
    ).json()["id"]


def _create_category(client: AuthedClient, name: str, type_: str) -> str:
    return client.post("/api/v1/categories", json={"name": name, "type": type_}).json()["id"]


class TestDashboardSummary:
    def test_balance_counts_only_paid_transactions(self, admin_client: AuthedClient) -> None:
        account_id = _create_account(admin_client, initial_balance="1000.00")
        income_id = _create_category(admin_client, "Vendas", "income")
        expense_id = _create_category(admin_client, "Aluguel", "expense")

        admin_client.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": account_id,
                "category_id": income_id,
                "type": "income",
                "amount": "500.00",
                "description": "Recebido",
                "due_date": "2026-08-05",
                "status": "paid",
            },
        )
        admin_client.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": account_id,
                "category_id": expense_id,
                "type": "expense",
                "amount": "200.00",
                "description": "Pago",
                "due_date": "2026-08-06",
                "status": "paid",
            },
        )
        admin_client.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": account_id,
                "category_id": expense_id,
                "type": "expense",
                "amount": "9999.00",
                "description": "Ainda não pago",
                "due_date": "2026-08-07",
            },
        )

        resp = admin_client.get(
            "/api/v1/dashboard/summary",
            params={"date_from": "2026-08-01", "date_to": "2026-08-31"},
        )
        body = resp.json()

        assert body["balance"] == "1300.00"
        assert body["income"] == "500.00"
        assert body["expenses"] == "200.00"
        assert body["profit"] == "300.00"

    def test_inactive_accounts_are_excluded_from_balance(self, admin_client: AuthedClient) -> None:
        account_id = _create_account(admin_client, initial_balance="500.00")
        admin_client.delete(f"/api/v1/accounts/{account_id}")

        resp = admin_client.get("/api/v1/dashboard/summary")
        assert Decimal(resp.json()["balance"]) == Decimal("0")


class TestCashFlow:
    def test_includes_pending_transactions(self, admin_client: AuthedClient) -> None:
        account_id = _create_account(admin_client)
        expense_id = _create_category(admin_client, "Aluguel", "expense")

        admin_client.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": account_id,
                "category_id": expense_id,
                "type": "expense",
                "amount": "300.00",
                "description": "Pendente futuro",
                "due_date": "2026-08-20",
            },
        )

        resp = admin_client.get(
            "/api/v1/dashboard/cash-flow",
            params={"date_from": "2026-08-01", "date_to": "2026-08-31"},
        )
        points = resp.json()["points"]

        assert len(points) == 1
        assert points[0]["date"] == "2026-08-20"
        assert points[0]["expenses"] == "300.00"
        assert points[0]["net"] == "-300.00"


class TestCategoryBreakdown:
    def test_groups_paid_transactions_by_category(self, admin_client: AuthedClient) -> None:
        account_id = _create_account(admin_client)
        vendas = _create_category(admin_client, "Vendas", "income")
        aluguel = _create_category(admin_client, "Aluguel", "expense")
        luz = _create_category(admin_client, "Luz", "expense")

        def tx(category_id: str, type_: str, amount: str, status: str = "paid") -> None:
            resp = admin_client.post(
                "/api/v1/transactions",
                json={
                    "bank_account_id": account_id,
                    "category_id": category_id,
                    "type": type_,
                    "amount": amount,
                    "description": "x",
                    "due_date": "2026-08-10",
                    "status": status,
                },
            )
            assert resp.status_code == 201

        tx(vendas, "income", "300.00")
        tx(vendas, "income", "200.00")
        tx(aluguel, "expense", "1000.00")
        tx(luz, "expense", "150.00")
        tx(luz, "expense", "999.00", status="pending")  # not realized: excluded

        resp = admin_client.get(
            "/api/v1/dashboard/by-category",
            params={"date_from": "2026-08-01", "date_to": "2026-08-31"},
        )
        assert resp.status_code == 200
        body = resp.json()
        assert [(i["name"], Decimal(i["total"])) for i in body["income"]] == [
            ("Vendas", Decimal("500.00"))
        ]
        assert [(i["name"], Decimal(i["total"])) for i in body["expenses"]] == [
            ("Aluguel", Decimal("1000.00")),
            ("Luz", Decimal("150.00")),
        ]

    def test_is_tenant_scoped(self, tenant_a: AuthedClient, tenant_b: AuthedClient) -> None:
        account_id = _create_account(tenant_a)
        vendas = _create_category(tenant_a, "Vendas", "income")
        tenant_a.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": account_id,
                "category_id": vendas,
                "type": "income",
                "amount": "10.00",
                "description": "x",
                "due_date": "2026-08-10",
                "status": "paid",
            },
        )
        body = tenant_b.get(
            "/api/v1/dashboard/by-category",
            params={"date_from": "2026-08-01", "date_to": "2026-08-31"},
        ).json()
        assert body["income"] == [] and body["expenses"] == []
