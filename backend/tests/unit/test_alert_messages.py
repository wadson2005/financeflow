import pytest

from app.services.alert_service import format_days


@pytest.mark.parametrize(
    ("days", "expected"), [(1, "1 dia"), (2, "2 dias"), (7, "7 dias"), (30, "30 dias")]
)
def test_format_days_uses_singular_only_for_one(days: int, expected: str) -> None:
    assert format_days(days) == expected
