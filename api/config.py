from functools import lru_cache
from pydantic import AnyHttpUrl
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Central configuration for the ContextForge API.

    Values can be overridden via environment variables with the `CF_` prefix,
    for example:

        CF_QUERY_TIMEOUT_SECONDS=90
        CF_RATE_LIMIT_REQUESTS_PER_MINUTE=120
    """

    # API metadata
    app_name: str = "ContextForge API"
    app_version: str = "1.0.0"
    environment: str = "development"

    # Timeouts
    query_timeout_seconds: int = 120

    # Rate limiting
    rate_limit_requests_per_minute: int = 60

    # Caching
    enable_query_cache: bool = True
    cache_ttl_seconds: int = 300
    cache_max_entries: int = 512

    # CORS / frontend integration
    frontend_origin: AnyHttpUrl | None = None

    class Config:
        env_prefix = "CF_"
        case_sensitive = False


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a singleton Settings instance."""

    return Settings()

