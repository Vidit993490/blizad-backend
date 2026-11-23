"""Environment-only settings. Nothing here is read from files committed to the repo."""
from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    supabase_url: str = ""
    supabase_anon_key: SecretStr = SecretStr("")
    supabase_service_role_key: SecretStr = SecretStr("")
    database_url: SecretStr = SecretStr("")
    openrouter_api_key: SecretStr = SecretStr("")
    openrouter_model: str = "openai/gpt-4.1"
    # Optional per-stage models. Unset = use openrouter_model, so the default behaviour is unchanged.
    openrouter_model_intake: str | None = None
    openrouter_model_plan: str | None = None
    openrouter_model_copy: str | None = None
    openrouter_model_review: str | None = None
    # "v2": Style DNA (code picks the look, the LLM plans the story). "v1": the archetype director, kept as a fallback.
    style_engine: Literal["v1", "v2"] = "v2"
    allowed_origins: str = ""  # comma-separated browser origins for CORS; empty = none
    daily_generation_quota: int = 5
    worker_concurrency: int = 2

    # Public guest tool. Disabled (503) until all three secrets/ids are set.
    guest_owner_id: str = ""  # auth.users id that owns every guest project
    guest_ip_salt: SecretStr = SecretStr("")  # HMAC key for hashing client IPs
    turnstile_secret: SecretStr = SecretStr("")
    guest_daily_per_ip: int = 3
    guest_daily_global: int = 100
    guest_max_chars: int = 800  # much tighter than the signed-in 4000: this is the public, unauthenticated door
    # "Try another look" (zero LLM calls, one render each): its own daily buckets, separate from the build quota above.
    guest_restyle_daily_per_ip: int = 10
    guest_restyle_daily_global: int = 500
    user_restyle_daily: int = 20
    trusted_proxy_hops: int = 0  # proxies in front of the API (Render = 1). 0 = ignore X-Forwarded-For

    @property
    def stage_models(self) -> dict[str, str]:
        from app.core.llm import stage_models_from

        return stage_models_from({
            "intake": self.openrouter_model_intake, "plan": self.openrouter_model_plan,
            "copy": self.openrouter_model_copy, "review": self.openrouter_model_review,
        })

    @property
    def guest_enabled(self) -> bool:
        return bool(self.guest_owner_id and self.guest_ip_salt.get_secret_value() and self.turnstile_secret.get_secret_value())

    @property
    def jwks_url(self) -> str:
        return f"{self.supabase_url.rstrip('/')}/auth/v1/.well-known/jwks.json"

    @property
    def jwt_issuer(self) -> str:
        return f"{self.supabase_url.rstrip('/')}/auth/v1"

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
