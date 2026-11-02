"""Passkey enrolment and sign-in end to end; a software authenticator (an EC P-256 key) stands in for the device."""

import hashlib
import json
import os
import struct
from urllib.parse import urlparse

import cbor2
import httpx
import pyotp
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from sqlalchemy import func, select
from webauthn.helpers import bytes_to_base64url

from app.core.config import get_settings
from app.db.session import SessionLocal
from app.modules.auth import mfa_service
from app.modules.auth.models import Passkey
from app.modules.users.models import User
from tests.integration.test_mfa_flow import PASSWORD, _auth, _client, _login, people  # noqa: F401

UP_UV = 0x01 | 0x04  # user present + user verified (the PIN / fingerprint step)


class SoftAuthenticator:
    def __init__(self) -> None:
        self.key = ec.generate_private_key(ec.SECP256R1())
        self.credential_id = b"ld-test-" + os.urandom(8)
        self.count = 0
        self.origin = get_settings().web_origin.rstrip("/")
        self.rp_hash = hashlib.sha256((urlparse(self.origin).hostname or "").encode()).digest()

    def _client_data(self, kind: str, challenge: str) -> bytes:
        return json.dumps({"type": kind, "challenge": challenge, "origin": self.origin}).encode()

    def _envelope(self, response: dict) -> dict:
        raw = bytes_to_base64url(self.credential_id)
        return {"id": raw, "rawId": raw, "type": "public-key", "response": response}

    def create(self, options: dict) -> dict:
        numbers = self.key.public_key().public_numbers()
        cose = cbor2.dumps({1: 2, 3: -7, -1: 1, -2: numbers.x.to_bytes(32, "big"), -3: numbers.y.to_bytes(32, "big")})
        attested = bytes(16) + struct.pack(">H", len(self.credential_id)) + self.credential_id + cose
        auth_data = self.rp_hash + bytes([UP_UV | 0x40]) + struct.pack(">I", self.count) + attested
        attestation = cbor2.dumps({"fmt": "none", "attStmt": {}, "authData": auth_data})
        client_data = self._client_data("webauthn.create", options["challenge"])
        return self._envelope(
            {
                "clientDataJSON": bytes_to_base64url(client_data),
                "attestationObject": bytes_to_base64url(attestation),
                "transports": ["internal"],
            }
        )

    def get(self, options: dict, flags: int = UP_UV) -> dict:
        self.count += 1
        auth_data = self.rp_hash + bytes([flags]) + struct.pack(">I", self.count)
        client_data = self._client_data("webauthn.get", options["challenge"])
        signature = self.key.sign(auth_data + hashlib.sha256(client_data).digest(), ec.ECDSA(hashes.SHA256()))
        return self._envelope(
            {
                "clientDataJSON": bytes_to_base64url(client_data),
                "authenticatorData": bytes_to_base64url(auth_data),
                "signature": bytes_to_base64url(signature),
            }
        )


async def _enrol(client: httpx.AsyncClient, device: SoftAuthenticator, **extra) -> httpx.Response:
    begun = (await client.post("/api/v1/auth/passkeys/register/options")).json()
    assert begun["options"]["authenticatorSelection"]["userVerification"] == "required"
    body = {"state": begun["state"], "credential": device.create(begun["options"]), "name": "Laptop", **extra}
    return await client.post("/api/v1/auth/passkeys/register", json=body)


async def _sign_in(device: SoftAuthenticator, **kw) -> httpx.Response:
    async with _client() as anon:
        begun = (await anon.post("/api/v1/auth/passkeys/login/options")).json()
        body = {"state": begun["state"], "credential": device.get(begun["options"], **kw)}
        return await anon.post("/api/v1/auth/passkeys/login", json=body)


async def test_passkey_enrols_signs_in_without_password_and_counts_as_2fa(people) -> None:  # noqa: F811
    device = SoftAuthenticator()
    async with _client() as client:
        logged = await _login(client, people["owner"])  # owner without TOTP: admin screens are locked
        assert logged["mfa_setup_required"] is True
        _auth(client, logged["access_token"])
        added = await _enrol(client, device)
        assert added.status_code == 201, added.text
        assert [p["name"] for p in (await client.get("/api/v1/auth/passkeys")).json()] == ["Laptop"]

    signed = await _sign_in(device)
    assert signed.status_code == 200, signed.text
    assert signed.json()["user"]["email"] == people["owner"].email
    assert signed.json()["mfa_setup_required"] is False  # the passkey is the second factor
    assert "set-cookie" in signed.headers

    # The passkey now guards the account: the password only reaches the second step, which the passkey answers.
    async with _client() as client:
        response = await client.post("/api/v1/auth/login", json={"email": people["owner"].email, "password": PASSWORD})
        challenge = response.json()
        assert challenge["mfa_required"] and challenge["methods"] == ["passkey"]
        no_code = await client.post(
            "/api/v1/auth/login/mfa", json={"mfa_token": challenge["mfa_token"], "code": "123456"}
        )
        assert no_code.json()["error"]["code"] == "passkey_needed"
        begun = (
            await client.post("/api/v1/auth/passkeys/mfa/options", json={"mfa_token": challenge["mfa_token"]})
        ).json()
        passkey = {"state": begun["state"], "credential": device.get(begun["options"])}
        done = await client.post(
            "/api/v1/auth/login/mfa", json={"mfa_token": challenge["mfa_token"], "passkey": passkey}
        )
        assert done.status_code == 200, done.text
        assert done.json()["user"]["email"] == people["owner"].email


async def test_passkey_sign_in_refuses_replay_missing_verification_and_strangers(people) -> None:  # noqa: F811
    device = SoftAuthenticator()
    async with _client() as client:
        _auth(client, (await _login(client, people["member"]))["access_token"])
        assert (await _enrol(client, device)).status_code == 201

    async with _client() as anon:
        begun = (await anon.post("/api/v1/auth/passkeys/login/options")).json()
        body = {"state": begun["state"], "credential": device.get(begun["options"])}
        assert (await anon.post("/api/v1/auth/passkeys/login", json=body)).status_code == 200
        replay = await anon.post("/api/v1/auth/passkeys/login", json=body)
        assert replay.json()["error"]["code"] == "passkey_state_invalid"

    assert (await _sign_in(device, flags=0x01)).status_code == 401  # touched, but no PIN / biometric
    assert (await _sign_in(SoftAuthenticator())).status_code == 401  # a key this server never saw


async def test_enrolment_needs_a_second_factor_when_totp_is_on_and_admin_reset_clears_passkeys(people) -> None:  # noqa: F811
    async with _client() as client:
        _auth(client, (await _login(client, people["co"]))["access_token"])
        secret = (await client.post("/api/v1/auth/mfa/setup")).json()["secret"]
        enabled = await client.post("/api/v1/auth/mfa/enable", json={"code": pyotp.TOTP(secret).now()})
        recovery = enabled.json()["recovery_codes"][0]

        missing = await _enrol(client, SoftAuthenticator())  # a session alone is not enough
        assert missing.status_code == 401 and missing.json()["error"]["code"] == "mfa_invalid_code", missing.text
        added = await _enrol(client, SoftAuthenticator(), recovery_code=recovery)
        assert added.status_code == 201, added.text

    async with _client() as client:  # both factors set up: the passkey is offered first, the code stays available
        response = await client.post("/api/v1/auth/login", json={"email": people["co"].email, "password": PASSWORD})
        assert response.json()["methods"] == ["passkey", "totp"]

    async with SessionLocal() as session:
        target = await session.get(User, people["co"].id)
        await mfa_service.admin_reset(session, actor=target, target=target)
        left = await session.scalar(select(func.count()).select_from(Passkey).where(Passkey.user_id == target.id))
    assert left == 0
