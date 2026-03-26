from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql+asyncpg://qe_user:qe_local_pass@localhost:5432/quantedge"
    sync_database_url: str = "postgresql://qe_user:qe_local_pass@localhost:5432/quantedge"

    # Cache
    redis_url: str = "redis://localhost:6379"

    # Auth
    jwt_secret: str = "dev-secret-change-in-prod"
    jwt_expiry_hours: int = 24

    # Models
    model_path: str = "./models"
    finbert_path: str = "./models/finbert"
    shap_cache_path: str = "./data/shap_cache"
    backtest_results_path: str = "./data/backtest_results"

    # App
    environment: str = "local"
    debug: bool = True

    # External APIs
    finnhub_api_key: str = ""
    finnhub_enabled: bool = False

    openmeteo_enabled: bool = True

    coingecko_enabled: bool = True

    kite_api_key: str = ""
    kite_access_token: str = ""
    kite_enabled: bool = False

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
