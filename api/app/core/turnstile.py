"""Cloudflare Turnstile server-side verification. Fails closed: any error counts as 'not verified'."""
from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable

import httpx

VERIFY_URL = "https://challenges.cloudflare.com/turnstile/v0/siteverify"
log = logging.getLogger("wb.turnstile")

type Verifier = Callable[[str, str | None, str], Awaitable[bool]]


async def verify_turnstile(token: str, ip: str | None, secret: str) -> bool:
    data = {"secret": secret, "response": token}
    if ip:
        data["remoteip"] = ip
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            resp = await client.post(VERIFY_URL, data=data)
        return resp.status_code == 200 and resp.json().get("success") is True
    except (httpx.HTTPError, ValueError):
        log.warning("turnstile verification request failed")  # never log the secret or the token
        return False
