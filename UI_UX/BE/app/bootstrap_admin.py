"""Create or repair the owner account from BOOTSTRAP_ADMIN_* env vars. Run: python -m app.bootstrap_admin"""

from __future__ import annotations

import asyncio

from sqlalchemy import select

from app.core.config import get_settings
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.modules.auth.models import Role, UserRole
from app.modules.users.models import User


async def main() -> None:
    settings = get_settings()
    if not settings.bootstrap_admin_email or not settings.bootstrap_admin_password:
        raise SystemExit("BOOTSTRAP_ADMIN_EMAIL and BOOTSTRAP_ADMIN_PASSWORD are required.")
    email = settings.bootstrap_admin_email.lower().strip()
    async with SessionLocal() as session:
        user = await session.scalar(select(User).where(User.email == email))
        if user is None:
            user = User(
                email=email,
                password_hash=hash_password(settings.bootstrap_admin_password),
                full_name=settings.bootstrap_admin_name,
            )
            session.add(user)
            await session.flush()
            created = True
        else:
            if not user.is_superuser:  # open sign-up lets anyone pre-register this address: check by hand
                raise SystemExit(f"{email} already exists and is not the owner; refusing to promote it.")
            created = False
        # Re-running never resets an existing password; it only restores owner flags.
        user.is_superuser = True
        user.account_status = "active"
        user.email_verified = True

        admin_role = await session.scalar(select(Role).where(Role.slug == "admin"))
        if admin_role is None:
            raise SystemExit("Role 'admin' is missing. Run `alembic upgrade head` first.")
        has_role = await session.scalar(
            select(UserRole).where(UserRole.user_id == user.id, UserRole.role_id == admin_role.id)
        )
        if has_role is None:
            session.add(UserRole(user_id=user.id, role_id=admin_role.id))
        await session.commit()
    print(f"owner {'created' if created else 'updated'}: {email}")


if __name__ == "__main__":
    asyncio.run(main())
