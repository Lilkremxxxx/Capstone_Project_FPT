"""Turn off two-factor authentication (TOTP and passkeys) for one account, from the server's shell.

For an owner who lost both the authenticator and the recovery codes: python -m app.reset_mfa owner@example.com
"""

from __future__ import annotations

import asyncio
import sys

from sqlalchemy import select, text

from app.db.session import SessionLocal
from app.modules.users.models import User


async def main(email: str) -> None:
    async with SessionLocal() as session:
        user = await session.scalar(select(User).where(User.email == email.lower().strip()))
        if user is None:
            raise SystemExit(f"no user with email {email}")
        user.totp_secret_enc = None
        user.totp_pending_enc = None
        user.totp_enabled_at = None
        user.totp_last_counter = None
        await session.execute(text("DELETE FROM app.recovery_codes WHERE user_id = :id"), {"id": user.id})
        await session.execute(text("DELETE FROM app.passkeys WHERE user_id = :id"), {"id": user.id})
        await session.execute(
            text("UPDATE app.refresh_sessions SET revoked_at = now() WHERE user_id = :id AND revoked_at IS NULL"),
            {"id": user.id},
        )
        await session.commit()
    print(f"2FA reset for {email}; all sessions signed out. Sign in and set it up again.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python -m app.reset_mfa <email>")
    asyncio.run(main(sys.argv[1]))
