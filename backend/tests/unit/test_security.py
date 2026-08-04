import uuid
from datetime import UTC, datetime, timedelta

import jwt
import pytest

from app.core.config import get_settings
from app.core.security import (
    create_access_token,
    decode_access_token,
    generate_refresh_token,
    hash_password,
    split_refresh_token,
    verify_password,
    verify_refresh_secret,
)


class TestPasswordHashing:
    def test_verify_succeeds_for_correct_password(self) -> None:
        hashed = hash_password("correct-horse")
        assert verify_password("correct-horse", hashed) is True

    def test_verify_fails_for_wrong_password(self) -> None:
        hashed = hash_password("correct-horse")
        assert verify_password("wrong-password", hashed) is False

    def test_hash_is_not_the_plaintext(self) -> None:
        assert hash_password("correct-horse") != "correct-horse"


class TestAccessToken:
    def test_round_trip_contains_expected_claims(self) -> None:
        user_id = uuid.uuid4()
        tenant_id = uuid.uuid4()
        token = create_access_token(user_id=user_id, tenant_id=tenant_id, role="admin")

        payload = decode_access_token(token)

        assert payload["sub"] == str(user_id)
        assert payload["tenant_id"] == str(tenant_id)
        assert payload["role"] == "admin"
        assert payload["type"] == "access"

    def test_rejects_tampered_token(self) -> None:
        token = create_access_token(user_id=uuid.uuid4(), tenant_id=uuid.uuid4(), role="admin")
        tampered = token[:-1] + ("A" if token[-1] != "A" else "B")

        with pytest.raises(jwt.InvalidTokenError):
            decode_access_token(tampered)

    def test_rejects_expired_token(self) -> None:
        settings = get_settings()
        expired_payload = {
            "sub": str(uuid.uuid4()),
            "tenant_id": str(uuid.uuid4()),
            "role": "admin",
            "type": "access",
            "iat": datetime.now(UTC) - timedelta(minutes=30),
            "exp": datetime.now(UTC) - timedelta(minutes=15),
        }
        expired_token = jwt.encode(
            expired_payload, settings.secret_key, algorithm=settings.jwt_algorithm
        )

        with pytest.raises(jwt.ExpiredSignatureError):
            decode_access_token(expired_token)

    def test_rejects_non_access_token_type(self) -> None:
        settings = get_settings()
        payload = {
            "sub": str(uuid.uuid4()),
            "tenant_id": str(uuid.uuid4()),
            "role": "admin",
            "type": "refresh",
            "iat": datetime.now(UTC),
            "exp": datetime.now(UTC) + timedelta(minutes=15),
        }
        token = jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)

        with pytest.raises(jwt.InvalidTokenError):
            decode_access_token(token)


class TestRefreshToken:
    def test_split_recovers_selector_and_secret(self) -> None:
        raw_token, selector, secret_hash = generate_refresh_token()

        parts = split_refresh_token(raw_token)

        assert parts is not None
        recovered_selector, recovered_secret = parts
        assert recovered_selector == selector
        assert verify_refresh_secret(recovered_secret, secret_hash) is True

    def test_verify_fails_for_wrong_secret(self) -> None:
        _raw_token, _selector, secret_hash = generate_refresh_token()
        assert verify_refresh_secret("not-the-secret", secret_hash) is False

    def test_split_rejects_malformed_token(self) -> None:
        assert split_refresh_token("no-dot-separator") is None
        assert split_refresh_token(".missing-selector") is None
        assert split_refresh_token("missing-secret.") is None
