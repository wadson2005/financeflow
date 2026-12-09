from datetime import date, timedelta

from tests.conftest import AuthedClient


def _create_account(client: AuthedClient, initial_balance: str = "0") -> str:
    return client.post(
        "/api/v1/accounts", json={"name": "Conta", "initial_balance": initial_balance}
    ).json()["id"]


def _create_category(client: AuthedClient, name: str, type_: str) -> str:
    return client.post("/api/v1/categories", json={"name": name, "type": type_}).json()["id"]


def _create_transaction(
    client: AuthedClient,
    *,
    account_id: str,
    category_id: str,
    type_: str,
    amount: str,
    due_date: str,
    description: str = "x",
    status: str = "pending",
) -> str:
    resp = client.post(
        "/api/v1/transactions",
        json={
            "bank_account_id": account_id,
            "category_id": category_id,
            "type": type_,
            "amount": amount,
            "description": description,
            "due_date": due_date,
            "status": status,
        },
    )
    return resp.json()["id"]


class TestAlertGeneration:
    def test_due_soon_alert_for_pending_transaction_within_threshold(
        self, admin_client: AuthedClient
    ) -> None:
        account_id = _create_account(admin_client)
        category_id = _create_category(admin_client, "Aluguel", "expense")
        due_soon_date = (date.today() + timedelta(days=3)).isoformat()
        _create_transaction(
            admin_client,
            account_id=account_id,
            category_id=category_id,
            type_="expense",
            amount="100.00",
            due_date=due_soon_date,
            description="Conta a vencer",
        )

        alerts = admin_client.get("/api/v1/alerts").json()

        assert any(a["type"] == "due_soon" for a in alerts)

    def test_overdue_alert_for_pending_transaction_past_due(
        self, admin_client: AuthedClient
    ) -> None:
        account_id = _create_account(admin_client)
        category_id = _create_category(admin_client, "Aluguel", "expense")
        overdue_date = (date.today() - timedelta(days=2)).isoformat()
        _create_transaction(
            admin_client,
            account_id=account_id,
            category_id=category_id,
            type_="expense",
            amount="100.00",
            due_date=overdue_date,
            description="Conta vencida",
        )

        alerts = admin_client.get("/api/v1/alerts").json()

        assert any(a["type"] == "overdue" for a in alerts)
        assert any(a["message"] == '"Conta vencida" está vencido há 2 dias' for a in alerts)

    def test_no_due_date_alerts_for_transactions_far_in_the_future(
        self, admin_client: AuthedClient
    ) -> None:
        account_id = _create_account(admin_client)
        category_id = _create_category(admin_client, "Aluguel", "expense")
        far_future = (date.today() + timedelta(days=60)).isoformat()
        _create_transaction(
            admin_client,
            account_id=account_id,
            category_id=category_id,
            type_="expense",
            amount="100.00",
            due_date=far_future,
        )

        alerts = admin_client.get("/api/v1/alerts").json()

        assert not any(a["type"] in ("due_soon", "overdue") for a in alerts)

    def test_paying_a_transaction_clears_its_alert(self, admin_client: AuthedClient) -> None:
        account_id = _create_account(admin_client)
        category_id = _create_category(admin_client, "Aluguel", "expense")
        overdue_date = (date.today() - timedelta(days=2)).isoformat()
        transaction_id = _create_transaction(
            admin_client,
            account_id=account_id,
            category_id=category_id,
            type_="expense",
            amount="100.00",
            due_date=overdue_date,
        )
        assert any(a["type"] == "overdue" for a in admin_client.get("/api/v1/alerts").json())

        admin_client.patch(f"/api/v1/transactions/{transaction_id}", json={"status": "paid"})

        alerts_after = admin_client.get("/api/v1/alerts").json()
        assert not any(a["type"] == "overdue" for a in alerts_after)

    def test_unusual_expense_requires_full_history(self, admin_client: AuthedClient) -> None:
        account_id = _create_account(admin_client)
        category_id = _create_category(admin_client, "Material", "expense")

        # Only 3 prior occurrences — not enough history (RN10 needs 6).
        for i in range(3):
            past_date = (date.today() - timedelta(days=20 - i)).isoformat()
            _create_transaction(
                admin_client,
                account_id=account_id,
                category_id=category_id,
                type_="expense",
                amount="100.00",
                due_date=past_date,
                status="paid",
            )
        _create_transaction(
            admin_client,
            account_id=account_id,
            category_id=category_id,
            type_="expense",
            amount="1000.00",
            due_date=date.today().isoformat(),
            description="Compra grande",
        )

        alerts = admin_client.get("/api/v1/alerts").json()

        assert not any(a["type"] == "unusual_expense" for a in alerts)

    def test_unusual_expense_detected_with_full_history(self, admin_client: AuthedClient) -> None:
        account_id = _create_account(admin_client)
        category_id = _create_category(admin_client, "Material", "expense")

        for i in range(6):
            past_date = (date.today() - timedelta(days=20 - i)).isoformat()
            _create_transaction(
                admin_client,
                account_id=account_id,
                category_id=category_id,
                type_="expense",
                amount="100.00",
                due_date=past_date,
                status="paid",
            )
        _create_transaction(
            admin_client,
            account_id=account_id,
            category_id=category_id,
            type_="expense",
            amount="1000.00",
            due_date=date.today().isoformat(),
            description="Compra atípica",
        )

        alerts = admin_client.get("/api/v1/alerts").json()

        assert any(a["type"] == "unusual_expense" for a in alerts)

    def test_negative_cash_flow_detected(self, admin_client: AuthedClient) -> None:
        account_id = _create_account(admin_client, initial_balance="0")
        category_id = _create_category(admin_client, "Aluguel", "expense")
        _create_transaction(
            admin_client,
            account_id=account_id,
            category_id=category_id,
            type_="expense",
            amount="500.00",
            due_date=(date.today() + timedelta(days=5)).isoformat(),
        )

        alerts = admin_client.get("/api/v1/alerts").json()

        assert any(a["type"] == "negative_cash_flow" for a in alerts)


class TestAlertReadState:
    def test_mark_read_persists_across_regeneration(self, admin_client: AuthedClient) -> None:
        account_id = _create_account(admin_client)
        category_id = _create_category(admin_client, "Aluguel", "expense")
        _create_transaction(
            admin_client,
            account_id=account_id,
            category_id=category_id,
            type_="expense",
            amount="100.00",
            due_date=(date.today() + timedelta(days=1)).isoformat(),
        )

        alerts = admin_client.get("/api/v1/alerts").json()
        due_soon = [a for a in alerts if a["type"] == "due_soon"]
        assert due_soon and due_soon[0]["message"].endswith("vence em 1 dia")
        alert_id = alerts[0]["id"]

        marked = admin_client.patch(f"/api/v1/alerts/{alert_id}/read")
        assert marked.status_code == 200
        assert marked.json()["is_read"] is True

        regenerated = admin_client.get("/api/v1/alerts").json()
        assert any(a["is_read"] for a in regenerated)

    def test_mark_unknown_alert_returns_404(self, admin_client: AuthedClient) -> None:
        resp = admin_client.patch("/api/v1/alerts/00000000-0000-0000-0000-000000000000/read")
        assert resp.status_code == 404
