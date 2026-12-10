"""Who may manage whom, and what a grant may contain. Pure functions so they are easy to test."""

from __future__ import annotations

import posixpath
import re
from dataclasses import dataclass

from app.core.exceptions import AppError

ROLE_RANK = {"normal": 0, "teammate": 1, "co_admin": 2, "admin": 3}
OWNER_RANK = 4  # is_superuser: above every role, including `admin`
# 16/11/2026: the UI shows "Admin" (the is_superuser account), "Co-admin" (co_admin) and "Người dùng" (normal).
# Only the Admin can make someone co-admin (rank check below); teammate stays in the DB, unused; role `admin` belongs to
# the superuser account only.
ASSIGNABLE_ROLES = ("normal", "co_admin")

RESOURCE_TYPES = ("folder", "database", "schema", "container", "unit", "script", "ssh", "agent", "project")
ACCESS_LEVELS = ("read", "write", "operate")
ACCOUNT_STATUSES = ("pending", "active", "disabled")

_NAME = re.compile(r"^(?!.*\.\.)[A-Za-z0-9_.:@/-]{1,200}\Z")  # no ".." in any resource type


@dataclass(frozen=True, slots=True)
class Actor:
    is_superuser: bool
    role: str

    @property
    def rank(self) -> int:
        return OWNER_RANK if self.is_superuser else ROLE_RANK.get(self.role, 0)


def _deny(message: str) -> AppError:
    return AppError(code="permission_denied", message=message, status_code=403)


def ensure_can_manage(actor: Actor, target: Actor) -> None:
    if actor.rank <= target.rank:
        raise _deny("You cannot manage a user with the same or a higher level.")


def ensure_can_assign_role(actor: Actor, role: str) -> None:
    if role not in ASSIGNABLE_ROLES:
        raise AppError(code="invalid_role", message="That role cannot be assigned.", status_code=422)
    if ROLE_RANK[role] >= actor.rank:
        raise _deny("You cannot assign a role at or above your own level.")


def ensure_can_set_destructive(actor: Actor, allow_destructive: bool) -> None:
    # The destructive column is the owner's call alone, whatever the actor's role.
    if allow_destructive and not actor.is_superuser:
        raise _deny("Only the owner can allow destructive actions.")


def ensure_can_grant_access(actor: Actor, access: str) -> None:
    # write / operate let a user change or run things on the host: the owner decides, a co-admin may only hand out read.
    if access in ("write", "operate") and not actor.is_superuser:
        raise _deny("Only the owner can grant write or operate access.")


def normalize_resource_ref(resource_type: str, resource_ref: str) -> str:
    """Folders become clean absolute paths; everything else must be a plain identifier."""
    if resource_type not in RESOURCE_TYPES:
        raise AppError(code="invalid_resource_type", message="Unknown resource type.", status_code=422)
    ref = resource_ref.strip()
    if resource_type == "folder":
        if not ref.startswith("/") or "\x00" in ref or ".." in ref.split("/"):
            raise AppError(code="invalid_resource_ref", message="Folder must be an absolute path.", status_code=422)
        ref = posixpath.normpath(ref)
        if ref == "/":
            raise AppError(
                code="invalid_resource_ref", message="Granting the whole disk is not allowed.", status_code=422
            )
        return ref
    if not _NAME.match(ref):
        raise AppError(code="invalid_resource_ref", message="Invalid resource name.", status_code=422)
    return ref
