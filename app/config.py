from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Marketplace Search API"
    database_url: str = "sqlite:///./marketplace.db"

    # Rate limiting
    rate_limit_requests: int = 100
    rate_limit_window_seconds: int = 60

    # Ranking weights (must sum to 1.0)
    text_match_weight: float = 0.35
    category_match_weight: float = 0.20
    popularity_weight: float = 0.25
    financing_weight: float = 0.10
    price_weight: float = 0.10

    class Config:
        env_file = ".env"


settings = Settings()
