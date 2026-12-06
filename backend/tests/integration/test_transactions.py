from tests.conftest import AuthedClient


def _create_account(client: AuthedClient, name: str = "Conta") -> str:
    return client.post("/api/v1/accounts", json={"name": name}).json()["id"]


def _create_category(client: AuthedClient, name: str, type_: str) -> str:
    return client.post("/api/v1/categories", json={"name": name, "type": type_}).json()["id"]


class TestTransactionsCrud:
    def test_create_and_get(self, admin_client: AuthedClient) -> None:
        account_id = _create_account(admin_client)
        category_id = _create_category(admin_client, "Vendas", "income")

        created = admin_client.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": account_id,
                "category_id": category_id,
                "type": "income",
                "amount": "500.00",
                "description": "Venda de serviço",
                "due_date": "2026-08-10",
            },
        )
        assert created.status_code == 201
        body = created.json()
        assert body["status"] == "pending"
        assert body["amount"] == "500.00"

        fetched = admin_client.get(f"/api/v1/transactions/{body['id']}")
        assert fetched.status_code == 200
        assert fetched.json()["description"] == "Venda de serviço"

    def test_rejects_type_category_mismatch(self, admin_client: AuthedClient) -> None:
        account_id = _create_account(admin_client)
        income_category_id = _create_category(admin_client, "Vendas", "income")

        resp = admin_client.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": account_id,
                "category_id": income_category_id,
                "type": "expense",
                "amount": "50.00",
                "description": "Tipo errado",
                "due_date": "2026-08-10",
            },
        )
        assert resp.status_code == 409

    def test_rejects_non_positive_amount(self, admin_client: AuthedClient) -> None:
        account_id = _create_account(admin_client)
        category_id = _create_category(admin_client, "Aluguel", "expense")

        for amount in ("-10", "0"):
            resp = admin_client.post(
                "/api/v1/transactions",
                json={
                    "bank_account_id": account_id,
                    "category_id": category_id,
                    "type": "expense",
                    "amount": amount,
                    "description": "Invalido",
                    "due_date": "2026-08-10",
                },
            )
            assert resp.status_code == 422

    def test_rejects_unknown_account(self, admin_client: AuthedClient) -> None:
        category_id = _create_category(admin_client, "Vendas", "income")

        resp = admin_client.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": "00000000-0000-0000-0000-000000000000",
                "category_id": category_id,
                "type": "income",
                "amount": "10.00",
                "description": "Sem conta",
                "due_date": "2026-08-10",
            },
        )
        assert resp.status_code == 404

    def test_update_revalidates_category_type_on_change(self, admin_client: AuthedClient) -> None:
        account_id = _create_account(admin_client)
        income_category_id = _create_category(admin_client, "Vendas", "income")
        expense_category_id = _create_category(admin_client, "Aluguel", "expense")

        created = admin_client.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": account_id,
                "category_id": income_category_id,
                "type": "income",
                "amount": "100.00",
                "description": "Venda",
                "due_date": "2026-08-10",
            },
        ).json()

        resp = admin_client.patch(
            f"/api/v1/transactions/{created['id']}",
            json={"category_id": expense_category_id},
        )
        assert resp.status_code == 409

    def test_update_partial_fields(self, admin_client: AuthedClient) -> None:
        account_id = _create_account(admin_client)
        category_id = _create_category(admin_client, "Vendas", "income")
        created = admin_client.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": account_id,
                "category_id": category_id,
                "type": "income",
                "amount": "100.00",
                "description": "Venda",
                "due_date": "2026-08-10",
            },
        ).json()

        resp = admin_client.patch(
            f"/api/v1/transactions/{created['id']}",
            json={"status": "paid", "paid_date": "2026-08-11"},
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "paid"
        assert resp.json()["amount"] == "100.00"

    def test_delete_is_soft_and_hides_from_reads(self, admin_client: AuthedClient) -> None:
        account_id = _create_account(admin_client)
        category_id = _create_category(admin_client, "Vendas", "income")
        created = admin_client.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": account_id,
                "category_id": category_id,
                "type": "income",
                "amount": "100.00",
                "description": "Venda",
                "due_date": "2026-08-10",
            },
        ).json()

        delete_resp = admin_client.delete(f"/api/v1/transactions/{created['id']}")
        assert delete_resp.status_code == 204

        assert admin_client.get(f"/api/v1/transactions/{created['id']}").status_code == 404
        assert admin_client.get("/api/v1/transactions").json()["items"] == []


class TestTransactionsListFiltersAndPagination:
    def test_filters_by_status(self, admin_client: AuthedClient) -> None:
        account_id = _create_account(admin_client)
        category_id = _create_category(admin_client, "Vendas", "income")

        admin_client.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": account_id,
                "category_id": category_id,
                "type": "income",
                "amount": "100.00",
                "description": "Pago",
                "due_date": "2026-08-10",
                "status": "paid",
            },
        )
        admin_client.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": account_id,
                "category_id": category_id,
                "type": "income",
                "amount": "200.00",
                "description": "Pendente",
                "due_date": "2026-08-11",
            },
        )

        resp = admin_client.get("/api/v1/transactions", params={"status": "paid"})
        body = resp.json()
        assert body["total"] == 1
        assert body["items"][0]["description"] == "Pago"

    def test_filters_by_search_text(self, admin_client: AuthedClient) -> None:
        account_id = _create_account(admin_client)
        category_id = _create_category(admin_client, "Aluguel", "expense")

        admin_client.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": account_id,
                "category_id": category_id,
                "type": "expense",
                "amount": "300.00",
                "description": "Aluguel do escritório",
                "due_date": "2026-08-05",
            },
        )
        admin_client.post(
            "/api/v1/transactions",
            json={
                "bank_account_id": account_id,
                "category_id": category_id,
                "type": "expense",
                "amount": "50.00",
                "description": "Internet",
                "due_date": "2026-08-06",
            },
        )

        resp = admin_client.get("/api/v1/transactions", params={"search": "aluguel"})
        body = resp.json()
        assert body["total"] == 1
        assert body["items"][0]["description"] == "Aluguel do escritório"

    def test_filters_by_date_range(self, admin_client: AuthedClient) -> None:
        account_id = _create_account(admin_client)
        category_id = _create_category(admin_client, "Vendas", "income")

        for day in ("2026-07-15", "2026-08-15", "2026-09-15"):
            admin_client.post(
                "/api/v1/transactions",
                json={
                    "bank_account_id": account_id,
                    "category_id": category_id,
                    "type": "income",
                    "amount": "10.00",
                    "description": f"Venda {day}",
                    "due_date": day,
                },
            )

        resp = admin_client.get(
            "/api/v1/transactions",
            params={"date_from": "2026-08-01", "date_to": "2026-08-31"},
        )
        body = resp.json()
        assert body["total"] == 1
        assert body["items"][0]["due_date"] == "2026-08-15"

    def test_pagination(self, admin_client: AuthedClient) -> None:
        account_id = _create_account(admin_client)
        category_id = _create_category(admin_client, "Vendas", "income")

        for i in range(3):
            admin_client.post(
                "/api/v1/transactions",
                json={
                    "bank_account_id": account_id,
                    "category_id": category_id,
                    "type": "income",
                    "amount": "10.00",
                    "description": f"Venda {i}",
                    "due_date": f"2026-08-{10 + i}",
                },
            )

        first_page = admin_client.get(
            "/api/v1/transactions", params={"limit": 2, "offset": 0}
        ).json()
        second_page = admin_client.get(
            "/api/v1/transactions", params={"limit": 2, "offset": 2}
        ).json()

        assert first_page["total"] == 3
        assert len(first_page["items"]) == 2
        assert len(second_page["items"]) == 1


class TestRecurrence:
    def _payload(self, client: AuthedClient, **overrides: object) -> dict[str, object]:
        return {
            "bank_account_id": _create_account(client),
            "category_id": _create_category(client, "Aluguel", "expense"),
            "type": "expense",
            "amount": "1000.00",
            "description": "Aluguel",
            "due_date": "2027-01-31",
            **overrides,
        }

    def _due_dates(self, client: AuthedClient) -> list[str]:
        items = client.get("/api/v1/transactions", params={"limit": 200}).json()["items"]
        return sorted(item["due_date"] for item in items)

    def test_monthly_series_clamps_to_month_end(self, admin_client: AuthedClient) -> None:
        resp = admin_client.post(
            "/api/v1/transactions",
            json=self._payload(admin_client, recurrence="monthly", recurrence_count=4),
        )
        assert resp.status_code == 201
        assert resp.json()["due_date"] == "2027-01-31"
        assert self._due_dates(admin_client) == [
            "2027-01-31",
            "2027-02-28",
            "2027-03-31",
            "2027-04-30",
        ]

    def test_weekly_series(self, admin_client: AuthedClient) -> None:
        admin_client.post(
            "/api/v1/transactions",
            json=self._payload(
                admin_client, due_date="2027-01-01", recurrence="weekly", recurrence_count=3
            ),
        )
        assert self._due_dates(admin_client) == ["2027-01-01", "2027-01-08", "2027-01-15"]

    def test_future_occurrences_are_pending(self, admin_client: AuthedClient) -> None:
        admin_client.post(
            "/api/v1/transactions",
            json=self._payload(
                admin_client,
                status="paid",
                paid_date="2027-01-31",
                recurrence="monthly",
                recurrence_count=2,
            ),
        )
        items = admin_client.get("/api/v1/transactions").json()["items"]
        by_date = {item["due_date"]: item for item in items}
        assert by_date["2027-01-31"]["status"] == "paid"
        assert by_date["2027-02-28"]["status"] == "pending"
        assert by_date["2027-02-28"]["paid_date"] is None

    def test_recurrence_without_count_creates_one(self, admin_client: AuthedClient) -> None:
        admin_client.post(
            "/api/v1/transactions", json=self._payload(admin_client, recurrence="monthly")
        )
        assert len(self._due_dates(admin_client)) == 1

    def test_count_requires_recurrence(self, admin_client: AuthedClient) -> None:
        resp = admin_client.post(
            "/api/v1/transactions", json=self._payload(admin_client, recurrence_count=3)
        )
        assert resp.status_code == 422

    def test_count_bounds(self, admin_client: AuthedClient) -> None:
        for count in (1, 61):
            resp = admin_client.post(
                "/api/v1/transactions",
                json=self._payload(admin_client, recurrence="monthly", recurrence_count=count),
            )
            assert resp.status_code == 422, count
