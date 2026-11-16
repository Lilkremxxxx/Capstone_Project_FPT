import pytest

from app.core.exceptions import AppError
from app.modules.admin.policy import (
    Actor,
    ensure_can_assign_role,
    ensure_can_manage,
    ensure_can_set_destructive,
    normalize_resource_ref,
)

OWNER = Actor(is_superuser=True, role="admin")
CO_ADMIN = Actor(is_superuser=False, role="co_admin")
TEAMMATE = Actor(is_superuser=False, role="teammate")
NORMAL = Actor(is_superuser=False, role="normal")


def test_owner_manages_everyone_co_admin_only_below_itself() -> None:
    for target in (CO_ADMIN, TEAMMATE, NORMAL):
        ensure_can_manage(OWNER, target)
    ensure_can_manage(CO_ADMIN, TEAMMATE)
    ensure_can_manage(CO_ADMIN, NORMAL)
    for target in (CO_ADMIN, OWNER):
        with pytest.raises(AppError):
            ensure_can_manage(CO_ADMIN, target)


def test_nobody_manages_themselves_or_a_peer() -> None:
    with pytest.raises(AppError):
        ensure_can_manage(OWNER, OWNER)
    with pytest.raises(AppError):
        ensure_can_manage(TEAMMATE, TEAMMATE)


def test_role_assignment_limits() -> None:
    admin = Actor(is_superuser=False, role="admin")
    ensure_can_assign_role(OWNER, "admin")  # only two roles since 16/11/2026: normal and admin
    ensure_can_assign_role(OWNER, "normal")
    ensure_can_assign_role(admin, "normal")
    with pytest.raises(AppError):
        ensure_can_assign_role(admin, "admin")  # cannot mint a peer
    for retired in ("teammate", "co_admin"):
        with pytest.raises(AppError):
            ensure_can_assign_role(OWNER, retired)


def test_only_the_owner_can_allow_destructive() -> None:
    ensure_can_set_destructive(OWNER, True)
    ensure_can_set_destructive(CO_ADMIN, False)
    with pytest.raises(AppError):
        ensure_can_set_destructive(CO_ADMIN, True)


@pytest.mark.parametrize("ref", ["/home/nhatbang/../etc", "relative/path", "/", "/a/../b"])
def test_bad_folder_refs_are_rejected(ref: str) -> None:
    with pytest.raises(AppError):
        normalize_resource_ref("folder", ref)


def test_folder_refs_are_normalised_and_names_validated() -> None:
    assert normalize_resource_ref("folder", " /home//nhatbang/Task_managemnt/ ") == "/home/nhatbang/Task_managemnt"
    assert normalize_resource_ref("database", "fin_cap") == "fin_cap"
    with pytest.raises(AppError):
        normalize_resource_ref("database", "fin_cap; drop table x")
    with pytest.raises(AppError):
        normalize_resource_ref("galaxy", "x")
