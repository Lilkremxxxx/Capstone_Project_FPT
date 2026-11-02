from app.core.security import create_access_token, decode_access_token, hash_password, verify_password


def test_password_hash_roundtrip() -> None:
    password = "ChangeMe123!"
    password_hash = hash_password(password)
    assert verify_password(password, password_hash) is True


def test_access_token_roundtrip() -> None:
    token = create_access_token(subject="123", permissions=["admin:read"])
    payload = decode_access_token(token)
    assert payload["sub"] == "123"
    assert payload["permissions"] == ["admin:read"]
