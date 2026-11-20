"""JWT verification against a locally generated ES256 key; no network, no Supabase."""
from __future__ import annotations

import time
from typing import Any

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import ec
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core import auth
from app.core.config import Settings, get_settings
from app.routers import health

SETTINGS = Settings(_env_file=None, supabase_url="https://example.supabase.co")  # never read the developer's real .env
KEY = ec.generate_private_key(ec.SECP256R1())
OTHER_KEY = ec.generate_private_key(ec.SECP256R1())


def make_token(key: Any = KEY, **overrides: Any) -> str:
    claims = {
        "sub": "user-1", "email": "a@b.co", "aud": "authenticated",
        "iss": SETTINGS.jwt_issuer, "exp": int(time.time()) + 600,
    }
    claims.update(overrides)
    return jwt.encode({k: v for k, v in claims.items() if v is not None}, key, algorithm="ES256")


def test_valid_token_decodes() -> None:
    claims = auth.decode_token(make_token(), SETTINGS, KEY.public_key())
    assert claims["sub"] == "user-1"


@pytest.mark.parametrize(
    "token",
    [
        make_token(exp=int(time.time()) - 10),
        make_token(aud="anon"),
        make_token(iss="https://evil.example/auth/v1"),
        make_token(key=OTHER_KEY),
        make_token(sub=None),
    ],
    ids=["expired", "wrong-audience", "wrong-issuer", "wrong-signature", "no-subject"],
)
def test_bad_tokens_rejected(token: str) -> None:
    with pytest.raises(jwt.PyJWTError):
        auth.decode_token(token, SETTINGS, KEY.public_key())


def test_alg_none_rejected() -> None:
    forged = jwt.encode({"sub": "x", "aud": "authenticated", "iss": SETTINGS.jwt_issuer,
                         "exp": int(time.time()) + 60}, key="", algorithm="none")
    with pytest.raises(jwt.PyJWTError):
        auth.decode_token(forged, SETTINGS, KEY.public_key())


def _client(monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setattr(auth, "_jwks_client", lambda _url: type("C", (), {
        "get_signing_key_from_jwt": staticmethod(lambda _t: type("K", (), {"key": KEY.public_key()})())})())
    app = FastAPI()
    app.dependency_overrides[get_settings] = lambda: SETTINGS
    app.include_router(health.router)

    class FakeConn:
        async def fetchval(self, _q: str) -> int:
            return 1

    class FakeAcquire:
        async def __aenter__(self) -> FakeConn:
            return FakeConn()

        async def __aexit__(self, *_: object) -> None:
            return None

    class FakePool:
        def acquire(self) -> FakeAcquire:
            return FakeAcquire()

    app.state.pool = FakePool()
    return TestClient(app)


def test_public_liveness_needs_no_token(monkeypatch: pytest.MonkeyPatch) -> None:
    assert _client(monkeypatch).get("/health").json() == {"status": "ok"}


def test_authenticated_health_requires_token(monkeypatch: pytest.MonkeyPatch) -> None:
    c = _client(monkeypatch)
    assert c.get("/v1/health").status_code == 401
    assert c.get("/v1/health", headers={"Authorization": "Bearer garbage"}).status_code == 401


def test_authenticated_health_accepts_valid_token(monkeypatch: pytest.MonkeyPatch) -> None:
    r = _client(monkeypatch).get("/v1/health", headers={"Authorization": f"Bearer {make_token()}"})
    assert r.status_code == 200 and r.json() == {"status": "ok", "user_id": "user-1"}
