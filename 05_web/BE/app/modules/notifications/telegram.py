"""Telegram alerts through the Bot API. The token never appears in logs or errors."""

from __future__ import annotations

import logging
import time
from collections import deque

import httpx

from app.core.config import get_settings
from app.modules.notifications.redact import redact

log = logging.getLogger(__name__)
# shortcut: per-process counters, reset on restart; fine for one backend worker.
_sent: deque[float] = deque()
_suppressed = 0
_keyed: dict[str, float] = {}  # last send per throttle key
CRITICAL_RESERVE = 5  # slots of the hourly cap that only critical alerts may use


def configured() -> bool:
    settings = get_settings()
    return bool(settings.telegram_bot_token and settings.telegram_chat_id)


async def send(text: str, *, critical: bool = False, key: str | None = None, key_cooldown: int = 600) -> bool:
    """Send one message. Over the hourly cap, messages are dropped and the next one reports how many.

    Non-critical messages stop CRITICAL_RESERVE short of the cap so a flood of signups cannot hide a real alert.
    A `key` lets a burst of the same kind (signups, failed logins) produce one message per `key_cooldown` seconds.
    """
    global _suppressed
    settings = get_settings()
    if not configured():
        return False
    now = time.monotonic()
    while _sent and now - _sent[0] > 3600:
        _sent.popleft()
    if key:
        for old in [k for k, t in _keyed.items() if now - t > 3600]:
            del _keyed[old]
        if now - _keyed.get(key, -1e9) < key_cooldown:
            return False
        _keyed[key] = now
    cap = settings.telegram_max_per_hour - (
        0 if critical else min(CRITICAL_RESERVE, settings.telegram_max_per_hour // 4)
    )
    if len(_sent) >= cap:
        _suppressed += 1
        return False
    if _suppressed:
        text += f"\n\n(+{_suppressed} cảnh báo khác đã bị gộp vì vượt giới hạn {settings.telegram_max_per_hour}/giờ)"
        _suppressed = 0
    _sent.append(now)
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(
                f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage",
                json={
                    "chat_id": settings.telegram_chat_id,
                    "text": redact(text)[:3900],
                    "disable_web_page_preview": True,
                },
            )
    except httpx.HTTPError:
        log.warning("telegram send failed (network)")  # the exception text contains the URL, i.e. the token
        return False
    if response.status_code != 200:
        log.warning("telegram send failed (status %s)", response.status_code)
        return False
    return True
