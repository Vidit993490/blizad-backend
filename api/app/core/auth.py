"""Supabase JWT verification. Authentication only: ownership (authorisation) is checked per query."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Annotated, Any

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient

from app.core.config import Settings, get_settings

_bearer = HTTPBearer(auto_error=False)
_ALGORITHMS = ["ES256", "RS256", "EdDSA"]


@dataclass(frozen=True)
class User:
    id: str
    email: str | None


@lru_cache
def _jwks_client(jwks_url: str) -> PyJWKClient:
    return PyJWKClient(jwks_url, cache_keys=True, lifespan=600)


def decode_token(token: str, settings: Settings, signing_key: Any | None = None) -> dict[str, Any]:
    """Verify signature, expiry, issuer and audience. `signing_key` is injectable for tests."""
    key = signing_key if signing_key is not None else _jwks_client(settings.jwks_url).get_signing_key_from_jwt(token).key
    claims: dict[str, Any] = jwt.decode(
        token,
        key,
        algorithms=_ALGORITHMS,
        audience="authenticated",
        issuer=settings.jwt_issuer,
        options={"require": ["exp", "sub", "iss", "aud"]},
    )
    return claims


def current_user(
    creds: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> User:
    if creds is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "missing bearer token")
    try:
        claims = decode_token(creds.credentials, settings)
    except jwt.PyJWTError as e:  # also covers PyJWKClientError (unknown key id, JWKS unreachable)
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "invalid token") from e
    return User(id=str(claims["sub"]), email=claims.get("email"))
