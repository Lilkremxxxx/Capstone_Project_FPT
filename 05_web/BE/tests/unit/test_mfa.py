import pyotp
import pytest

from app.core.exceptions import AppError
from app.core.security import create_access_token, create_mfa_token, decode_access_token, decode_mfa_token
from app.modules.auth import mfa


def test_secret_roundtrip_and_encryption_hides_it() -> None:
    secret = mfa.new_secret()
    stored = mfa.encrypt_secret(secret)
    assert secret not in stored
    assert mfa.decrypt_secret(stored) == secret
    assert mfa.decrypt_secret("not-a-token") is None


def test_valid_code_is_accepted_once_and_replays_are_refused() -> None:
    secret = mfa.new_secret()
    totp = pyotp.TOTP(secret)
    now = 1_800_000_000.0
    code = totp.at(now)
    counter = mfa.verify_code(secret, code, last_counter=None, now=now)
    assert counter == int(now // 30)
    assert mfa.verify_code(secret, code, last_counter=counter, now=now) is None  # same code again
    older = totp.at(now - 30)
    assert mfa.verify_code(secret, older, last_counter=counter, now=now) is None  # a step we already passed


def test_one_step_of_clock_drift_is_tolerated_but_not_two() -> None:
    secret = mfa.new_secret()
    totp = pyotp.TOTP(secret)
    now = 1_800_000_000.0
    assert mfa.verify_code(secret, totp.at(now - 30), last_counter=None, now=now) is not None
    assert mfa.verify_code(secret, totp.at(now + 30), last_counter=None, now=now) is not None
    assert mfa.verify_code(secret, totp.at(now - 90), last_counter=None, now=now) is None


@pytest.mark.parametrize("code", ["", "12345", "1234567", "abcdef"])
def test_malformed_codes_never_verify(code: str) -> None:
    assert mfa.verify_code(mfa.new_secret(), code, last_counter=None) is None


def test_recovery_codes_are_unique_hashed_and_normalised() -> None:
    codes = mfa.generate_recovery_codes()
    assert len(set(codes)) == mfa.RECOVERY_CODE_COUNT
    first = codes[0]
    assert len(first) == 11 and first[5] == "-"
    assert mfa.hash_recovery_code(first) == mfa.hash_recovery_code(first.upper().replace("-", " "))
    assert mfa.hash_recovery_code(first) != mfa.hash_recovery_code(codes[1])
    assert first not in mfa.hash_recovery_code(first)


def test_qr_is_an_svg_of_the_provisioning_uri() -> None:
    uri = mfa.provisioning_uri(mfa.new_secret(), "owner@example.com")
    assert uri.startswith("otpauth://totp/") and "issuer=" in uri
    svg = mfa.qr_svg(uri)
    assert svg.lstrip().startswith("<svg") and "</svg>" in svg


def test_a_challenge_token_cannot_be_used_as_an_access_token_or_vice_versa() -> None:
    challenge = create_mfa_token(subject="user-1")
    assert decode_mfa_token(challenge) == "user-1"
    with pytest.raises(AppError):
        decode_access_token(challenge)
    with pytest.raises(AppError):
        decode_mfa_token(create_access_token(subject="user-1", permissions=[]))
    with pytest.raises(AppError):
        decode_mfa_token("garbage")
