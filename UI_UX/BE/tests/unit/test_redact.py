import pytest

from app.modules.notifications.redact import redact


@pytest.mark.parametrize(
    "raw,secret",
    [
        ("token 8618243368:AAH_abcdefghijklmnopqrstuvwxyz012345 rejected", "AAH_abcdefghijklmnopqrstuvwxyz012345"),
        ("Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.payload.sig", "eyJhbGciOiJIUzI1NiJ9"),
        ("postgresql://cloud:cloud_pass@100.82.138.69:5432/fin_cap", "cloud_pass"),
        ("redis-cli -a x PASSWORD=hunter2hunter2 run", "hunter2hunter2"),
        ("GEMINI_API_KEY=AIzaSyA1234567890abcdefghijklmnopqrstuv", "AIzaSyA1234567890"),
        ('{"client_secret": "s3cr3t-value"}', "s3cr3t-value"),
        ("-----BEGIN RSA PRIVATE KEY-----\nMIIE\n-----END RSA PRIVATE KEY-----", "MIIE"),
    ],
)
def test_secrets_are_removed(raw: str, secret: str) -> None:
    assert secret not in redact(raw)


def test_ordinary_log_lines_are_untouched() -> None:
    line = "2026-10-18T12:22:01+0700 nhatbang python[1]: gateway failed to connect any configured platform"
    assert redact(line) == line


def test_keeps_the_key_name_so_the_line_stays_readable() -> None:
    assert redact("password=abc123") == "password=[redacted]"


def test_audit_more_token_shapes_are_masked() -> None:
    jwt = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"
    samples = {
        jwt: "[jwt]",
        "AKIAIOSFODNN7EXAMPLE": "[aws-key]",
        "ghp_" + "a" * 36: "[github-token]",
        "ya29." + "a" * 40: "[google-token]",
        "GOCSPX-abcdefghij1234567890": "[google-secret]",
        "Authorization: Basic dXNlcjpwYXNzd29yZDEyMzQ1Ng==": "Basic [redacted]",
    }
    for raw, marker in samples.items():
        out = redact(f"x {raw} y")
        assert marker in out and raw.split(" ")[-1] not in out, raw
