from __future__ import annotations

from urllib.parse import urlsplit

from fastapi import APIRouter, Depends, Query, Request, Response, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.exceptions import AppError
from app.core.rate_limit import rate_limit
from app.db.session import get_session
from app.modules.auth import google, mfa_service
from app.modules.auth.permissions import get_current_principal
from app.modules.auth.schemas import (
    AuthResponse,
    ChangePasswordRequest,
    CurrentUserResponse,
    LoginRequest,
    MfaChallengeResponse,
    MfaCodeRequest,
    MfaDisableRequest,
    MfaEnableRequest,
    MfaLoginRequest,
    MfaSetupResponse,
    MfaStatusResponse,
    ReauthIn,
    RecoveryCodesResponse,
    RegisterRequest,
    RegisterResponse,
)
from app.modules.auth.service import (
    change_password,
    google_login,
    login_user,
    logout_user_session,
    needs_mfa_setup,
    refresh_user_session,
    register_user,
)
from app.modules.notifications.service import notify
from app.modules.users.schemas import UserOut

router = APIRouter()


def _set_refresh_cookie(response: Response, raw_refresh_token: str) -> None:
    settings = get_settings()
    response.set_cookie(
        key=settings.cookie_name,
        value=raw_refresh_token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite=settings.cookie_samesite,
        max_age=settings.refresh_cookie_max_age,
        domain=settings.cookie_domain or None,
        path="/",
    )


def _clear_refresh_cookie(response: Response) -> None:
    settings = get_settings()
    response.delete_cookie(key=settings.cookie_name, domain=settings.cookie_domain or None, path="/")


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_202_ACCEPTED,
    dependencies=[Depends(rate_limit("auth_register", limit=10, window_seconds=60))],
)
async def register(
    payload: RegisterRequest,
    request: Request,
    session: AsyncSession = Depends(get_session),
) -> RegisterResponse:
    return await register_user(
        session,
        payload=payload,
        user_agent=request.headers.get("user-agent"),
        ip_address=request.client.host if request.client else None,
    )


@router.post(
    "/login",
    response_model=AuthResponse | MfaChallengeResponse,
    dependencies=[Depends(rate_limit("auth_login", limit=10, window_seconds=60))],
)
async def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    session: AsyncSession = Depends(get_session),
) -> AuthResponse | MfaChallengeResponse:
    result = await login_user(
        session,
        email=payload.email,
        password=payload.password,
        user_agent=request.headers.get("user-agent"),
        ip_address=request.client.host if request.client else None,
    )
    if isinstance(result, MfaChallengeResponse):
        return result
    auth_response, refresh_token = result
    _set_refresh_cookie(response, refresh_token)
    return auth_response


@router.post(
    "/refresh",
    response_model=AuthResponse,
    dependencies=[Depends(rate_limit("auth_refresh", limit=30, window_seconds=60))],
)
async def refresh_session(
    request: Request,
    response: Response,
    session: AsyncSession = Depends(get_session),
) -> AuthResponse:
    settings = get_settings()
    raw_refresh_token = request.cookies.get(settings.cookie_name)
    auth_response, new_refresh_token = await refresh_user_session(
        session,
        raw_refresh_token=raw_refresh_token or "",
        user_agent=request.headers.get("user-agent"),
        ip_address=request.client.host if request.client else None,
    )
    _set_refresh_cookie(response, new_refresh_token)
    return auth_response


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    request: Request,
    response: Response,
    session: AsyncSession = Depends(get_session),
) -> Response:
    settings = get_settings()
    await logout_user_session(session, raw_refresh_token=request.cookies.get(settings.cookie_name))
    _clear_refresh_cookie(response)
    return Response(status_code=status.HTTP_204_NO_CONTENT, headers=response.headers)


@router.get("/me", response_model=CurrentUserResponse)
async def me(
    principal=Depends(get_current_principal), session: AsyncSession = Depends(get_session)
) -> CurrentUserResponse:
    return CurrentUserResponse(
        user=UserOut.model_validate(principal.user),
        permissions=sorted(principal.permissions),
        mfa_setup_required=await needs_mfa_setup(session, principal.user),
    )


@router.post(
    "/change-password",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(rate_limit("auth_change_password", limit=5, window_seconds=60))],
)
async def change_my_password(
    payload: ChangePasswordRequest,
    response: Response,
    principal=Depends(get_current_principal),
    session: AsyncSession = Depends(get_session),
) -> Response:
    await change_password(
        session, user=principal.user, current_password=payload.current_password, new_password=payload.new_password
    )
    _clear_refresh_cookie(response)
    return Response(status_code=status.HTTP_204_NO_CONTENT, headers=response.headers)


@router.post(
    "/login/mfa",
    response_model=AuthResponse,
    dependencies=[Depends(rate_limit("auth_mfa", limit=12, window_seconds=60))],
)
async def login_mfa(
    payload: MfaLoginRequest,
    request: Request,
    response: Response,
    session: AsyncSession = Depends(get_session),
) -> AuthResponse:
    auth_response, refresh_token = await mfa_service.login_with_mfa(
        session,
        mfa_token=payload.mfa_token,
        code=payload.code,
        recovery_code=payload.recovery_code,
        passkey=payload.passkey,
        user_agent=request.headers.get("user-agent"),
        ip_address=request.client.host if request.client else None,
    )
    _set_refresh_cookie(response, refresh_token)
    return auth_response


@router.get("/mfa", response_model=MfaStatusResponse)
async def mfa_status(
    principal=Depends(get_current_principal), session: AsyncSession = Depends(get_session)
) -> MfaStatusResponse:
    return await mfa_service.status(session, principal.user)


@router.post(
    "/mfa/setup",
    response_model=MfaSetupResponse,
    dependencies=[Depends(rate_limit("auth_mfa_setup", limit=10, window_seconds=60))],
)
async def mfa_setup(
    proof: ReauthIn | None = None,
    principal=Depends(get_current_principal),
    session: AsyncSession = Depends(get_session),
) -> MfaSetupResponse:
    await mfa_service.require_reauth(session, principal, proof)
    return await mfa_service.begin_setup(session, principal.user)


@router.post(
    "/mfa/enable",
    response_model=RecoveryCodesResponse,
    dependencies=[Depends(rate_limit("auth_mfa", limit=12, window_seconds=60))],
)
async def mfa_enable(
    payload: MfaEnableRequest,
    principal=Depends(get_current_principal),
    session: AsyncSession = Depends(get_session),
) -> RecoveryCodesResponse:
    await mfa_service.require_reauth(session, principal, payload)
    return RecoveryCodesResponse(recovery_codes=await mfa_service.enable(session, principal.user, code=payload.code))


@router.post(
    "/mfa/recovery-codes",
    response_model=RecoveryCodesResponse,
    dependencies=[Depends(rate_limit("auth_mfa", limit=12, window_seconds=60))],
)
async def mfa_recovery_codes(
    payload: MfaCodeRequest,
    principal=Depends(get_current_principal),
    session: AsyncSession = Depends(get_session),
) -> RecoveryCodesResponse:
    codes = await mfa_service.regenerate_recovery_codes(session, principal.user, code=payload.code)
    return RecoveryCodesResponse(recovery_codes=codes)


@router.post(
    "/mfa/disable",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(rate_limit("auth_mfa", limit=12, window_seconds=60))],
)
async def mfa_disable(
    payload: MfaDisableRequest,
    response: Response,
    principal=Depends(get_current_principal),
    session: AsyncSession = Depends(get_session),
) -> Response:
    await mfa_service.disable(
        session, principal.user, password=payload.password, code=payload.code, recovery_code=payload.recovery_code
    )
    _clear_refresh_cookie(response)
    return Response(status_code=status.HTTP_204_NO_CONTENT, headers=response.headers)


def _to_login(error: str | None = None, fragment: str = "") -> RedirectResponse:
    response = RedirectResponse(f"/login{'?error=' + error if error else ''}{fragment}", status_code=303)
    response.delete_cookie(google.COOKIE, path=google.COOKIE_PATH)
    return response


@router.get("/google/start", dependencies=[Depends(rate_limit("auth_google", limit=20, window_seconds=60))])
async def google_start(request: Request) -> RedirectResponse:
    if not google.configured():
        return _to_login("google_not_configured")
    # The state cookie is per host but Google always returns to the WEB_ORIGIN host: start there, or the cookie is lost.
    canonical = urlsplit(get_settings().web_origin)
    host = (request.headers.get("x-forwarded-host") or request.headers.get("host") or "").split(":")[0]
    if canonical.hostname and host and host != canonical.hostname and get_settings().app_env == "production":
        return RedirectResponse(f"{canonical.scheme}://{canonical.netloc}{google.COOKIE_PATH}/start", status_code=303)
    url, state_cookie = google.start()
    response = RedirectResponse(url, status_code=303)
    response.set_cookie(
        google.COOKIE,
        state_cookie,
        max_age=600,
        httponly=True,
        secure=get_settings().cookie_secure,
        samesite="lax",  # Strict would drop the cookie on the redirect back from Google
        path=google.COOKIE_PATH,
    )
    return response


@router.get("/google/callback", dependencies=[Depends(rate_limit("auth_google", limit=20, window_seconds=60))])
async def google_callback(
    request: Request,
    code: str | None = Query(default=None, max_length=2048),
    state: str | None = Query(default=None, max_length=256),
    session: AsyncSession = Depends(get_session),
) -> RedirectResponse:
    if not code or not state:  # the user closed the consent screen, or Google reported an error
        return _to_login("google_failed")
    try:
        identity = await google.exchange(code=code, state=state, cookie=request.cookies.get(google.COOKIE))
        user = await google.resolve_user(session, identity)
        result = await google_login(
            session,
            user=user,
            user_agent=request.headers.get("user-agent"),
            ip_address=request.client.host if request.client else None,
        )
    except google.GoogleLoginError as exc:
        return _to_login(exc.code)
    except AppError as exc:
        await session.commit()  # keep the pending account / link that was just created
        if exc.code == "account_pending":
            await notify(
                session, kind="security.signup", severity="info", title=f"Đăng ký (Google) chờ duyệt: {identity.email}",
                dedupe_key=f"signup:{identity.email}", cooldown_seconds=86400, telegram_key="signup",
            )  # fmt: skip
        return _to_login(
            {
                "account_pending": "google_pending",
                "account_inactive": "google_disabled",
                "passkey_required": "passkey_required",
            }.get(exc.code, "google_failed")
        )
    if isinstance(result, MfaChallengeResponse):
        await session.commit()
        # fragment: never sent to a server or logged
        return _to_login(fragment=f"#mfa={result.mfa_token}&methods={','.join(result.methods)}")
    auth_response, refresh_token = result
    # The fragment tells the SPA a refresh cookie was just set (its "signed in before" hint may have been cleared).
    response = RedirectResponse("/app#signed_in", status_code=303)
    response.delete_cookie(google.COOKIE, path=google.COOKIE_PATH)
    _set_refresh_cookie(response, refresh_token)
    _ = auth_response
    return response
