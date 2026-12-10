"""Needs the real finstar_app database; creates throwaway users and removes them (and their audit rows)."""

import uuid

import httpx
import pytest
from sqlalchemy import select, text

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.main import app
from app.modules.auth.models import Role, UserRole
from app.modules.users.models import User

PASSWORD = "Sup3r-secret-pass"
NEW_PASSWORD = "An0ther-secret-pass"


async def _make_user(tag: str, *, role: str, status: str = "active", superuser: bool = False) -> User:
    async with SessionLocal() as session:
        user = User(
            email=f"adm-{tag}-{uuid.uuid4().hex[:6]}@example.com",
            password_hash=hash_password(PASSWORD),
            full_name=tag,
            account_status=status,
            is_superuser=superuser,
        )
        session.add(user)
        await session.flush()
        role_row = await session.scalar(select(Role).where(Role.slug == role))
        session.add(UserRole(user_id=user.id, role_id=role_row.id))
        await session.commit()
        return user


@pytest.fixture
async def world():
    users = {
        "owner": await _make_user("owner", role="admin", superuser=True),
        "co": await _make_user("co", role="co_admin"),
        "co2": await _make_user("co2", role="co_admin"),
        "pending": await _make_user("pending", role="normal", status="pending"),
        "pending2": await _make_user("pending2", role="normal", status="pending"),
        "normal": await _make_user("normal", role="normal"),
    }
    yield users
    ids = [str(u.id) for u in users.values()]
    async with SessionLocal() as session:
        await session.execute(
            text(
                "DELETE FROM app.audit_logs WHERE actor_user_id = ANY(CAST(:uuids AS uuid[])) "
                "OR target_id = ANY(CAST(:texts AS text[]))"
            ),
            {"uuids": ids, "texts": ids},
        )
        await session.execute(text("DELETE FROM app.users WHERE id = ANY(CAST(:ids AS uuid[]))"), {"ids": ids})
        await session.commit()


async def _client_for(user: User, password: str = PASSWORD) -> httpx.AsyncClient:
    client = httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")
    response = await client.post("/api/v1/auth/login", json={"email": user.email, "password": password})
    assert response.status_code == 200, response.text
    client.headers["authorization"] = f"Bearer {response.json()['access_token']}"
    return client


async def test_owner_approves_and_assigns_roles(world) -> None:
    owner = await _client_for(world["owner"])
    pending = await owner.get("/api/v1/admin/users", params={"account_status": "pending"})
    assert str(world["pending"].id) in [u["id"] for u in pending.json()]

    approved = await owner.patch(
        f"/api/v1/admin/users/{world['pending'].id}", json={"account_status": "active", "role": "co_admin"}
    )
    assert approved.status_code == 200
    assert approved.json()["account_status"] == "active"
    assert approved.json()["role"] == "co_admin"

    logs = await owner.get("/api/v1/admin/audit-logs", params={"limit": 50})
    assert any(
        entry["event_type"] == "admin.user.update" and entry["target_id"] == str(world["pending"].id)
        for entry in logs.json()
    )
    await owner.aclose()


async def test_co_admin_limits(world) -> None:
    co = await _client_for(world["co"])

    ok = await co.patch(f"/api/v1/admin/users/{world['pending2'].id}", json={"account_status": "active"})
    assert ok.status_code == 200

    disable_peer = await co.patch(f"/api/v1/admin/users/{world['co2'].id}", json={"account_status": "disabled"})
    assert disable_peer.status_code == 403
    demote_owner = await co.patch(f"/api/v1/admin/users/{world['owner'].id}", json={"role": "normal"})
    assert demote_owner.status_code == 403
    mint_peer = await co.patch(f"/api/v1/admin/users/{world['normal'].id}", json={"role": "co_admin"})
    assert mint_peer.status_code == 403

    target = world["normal"].id
    folder = "/home/nhatbang/Task_managemnt"
    destructive = await co.post(
        f"/api/v1/admin/users/{target}/grants",
        json={"resource_type": "folder", "resource_ref": folder, "access": "read", "allow_destructive": True},
    )
    assert destructive.status_code == 403
    for level in ("write", "operate"):  # a co-admin may only hand out read access
        refused = await co.post(
            f"/api/v1/admin/users/{target}/grants",
            json={"resource_type": "folder", "resource_ref": folder, "access": level},
        )
        assert refused.status_code == 403, level

    created = await co.post(
        f"/api/v1/admin/users/{target}/grants",
        json={"resource_type": "folder", "resource_ref": "/home/nhatbang//Task_managemnt/", "access": "read"},
    )
    assert created.status_code == 201
    assert created.json()["resource_ref"] == folder
    assert created.json()["allow_destructive"] is False

    again = await co.post(
        f"/api/v1/admin/users/{target}/grants",
        json={"resource_type": "folder", "resource_ref": folder, "access": "read"},
    )
    assert again.status_code == 409

    toggle = await co.patch(f"/api/v1/admin/grants/{created.json()['id']}", json={"allow_destructive": True})
    assert toggle.status_code == 403
    upgrade = await co.patch(f"/api/v1/admin/grants/{created.json()['id']}", json={"access": "operate"})
    assert upgrade.status_code == 403
    assert (await co.get(f"/api/v1/admin/users/{world['owner'].id}/grants")).status_code == 403  # above the actor
    assert (await co.get(f"/api/v1/admin/users/{world['co2'].id}/grants")).status_code == 403  # a peer
    assert (await co.get(f"/api/v1/admin/users/{target}/grants")).status_code == 200
    await co.aclose()


async def test_owner_controls_destructive_and_validates_refs(world) -> None:
    owner = await _client_for(world["owner"])
    target = world["normal"].id

    bad = await owner.post(
        f"/api/v1/admin/users/{target}/grants",
        json={"resource_type": "folder", "resource_ref": "/home/../etc", "access": "read"},
    )
    assert bad.status_code == 422

    for kind in ("script", "database", "ssh"):  # ".." is refused for every resource type, not only folders
        dots = await owner.post(
            f"/api/v1/admin/users/{target}/grants",
            json={"resource_type": kind, "resource_ref": "../../etc/passwd", "access": "read"},
        )
        assert dots.status_code == 422, kind
    owner_write = await owner.post(  # the owner may still hand out write
        f"/api/v1/admin/users/{target}/grants",
        json={"resource_type": "folder", "resource_ref": "/home/nhatbang/Data", "access": "write"},
    )
    assert owner_write.status_code == 201
    await owner.delete(f"/api/v1/admin/grants/{owner_write.json()['id']}")

    created = await owner.post(
        f"/api/v1/admin/users/{target}/grants",
        json={"resource_type": "database", "resource_ref": "fin_cap", "access": "read"},
    )
    grant_id = created.json()["id"]
    toggled = await owner.patch(f"/api/v1/admin/grants/{grant_id}", json={"allow_destructive": True})
    assert toggled.status_code == 200
    assert toggled.json()["allow_destructive"] is True

    listed = await owner.get(f"/api/v1/admin/users/{target}/grants")
    assert [g["resource_ref"] for g in listed.json()] == ["fin_cap"]

    assert (await owner.delete(f"/api/v1/admin/grants/{grant_id}")).status_code == 204
    assert (await owner.get(f"/api/v1/admin/users/{target}/grants")).json() == []
    await owner.aclose()


async def test_normal_user_cannot_use_admin_api(world) -> None:
    normal = await _client_for(world["normal"])
    assert (await normal.get("/api/v1/admin/users")).status_code == 403
    await normal.aclose()


async def test_disabling_blocks_login(world) -> None:
    owner = await _client_for(world["owner"])
    victim = await _client_for(world["normal"])
    disabled = await owner.patch(f"/api/v1/admin/users/{world['normal'].id}", json={"account_status": "disabled"})
    assert disabled.status_code == 200

    relogin = await victim.post("/api/v1/auth/login", json={"email": world["normal"].email, "password": PASSWORD})
    assert relogin.status_code == 403
    assert relogin.json()["error"]["code"] == "account_inactive"
    await owner.aclose()
    await victim.aclose()


async def test_change_password(world) -> None:
    user = world["normal"]
    client = await _client_for(user)

    wrong = await client.post(
        "/api/v1/auth/change-password", json={"current_password": "not-the-password", "new_password": NEW_PASSWORD}
    )
    assert wrong.status_code == 400

    changed = await client.post(
        "/api/v1/auth/change-password", json={"current_password": PASSWORD, "new_password": NEW_PASSWORD}
    )
    assert changed.status_code == 204

    old = await client.post("/api/v1/auth/login", json={"email": user.email, "password": PASSWORD})
    assert old.status_code == 401
    new = await client.post("/api/v1/auth/login", json={"email": user.email, "password": NEW_PASSWORD})
    assert new.status_code == 200
    await client.aclose()
