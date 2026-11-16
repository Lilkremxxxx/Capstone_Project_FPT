from unittest.mock import MagicMock

import httpx
import pytest

from app.core.security import create_access_token, decode_access_token, hash_password, verify_password
from app.main import create_app
from app.modules.auth.permissions import get_current_principal
from app.modules.auth.service import Principal


def test_password_hash_roundtrip() -> None:
    password = "ChangeMe123!"
    password_hash = hash_password(password)
    assert verify_password(password, password_hash) is True


def test_access_token_roundtrip() -> None:
    token = create_access_token(subject="123", permissions=["admin:read"])
    payload = decode_access_token(token)
    assert payload["sub"] == "123"
    assert payload["permissions"] == ["admin:read"]


@pytest.mark.asyncio
async def test_pipeline_endpoint_requires_ops_read() -> None:
    app = create_app()
    user = MagicMock()
    user.is_superuser = False
    user.totp_enabled = True
    principal = Principal(user=user, permissions=set())

    app.dependency_overrides[get_current_principal] = lambda: principal

    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/v1/pipeline/status")
        assert response.status_code == 403
        data = response.json()
        assert data["error"]["code"] == "permission_denied"
