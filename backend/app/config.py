"""
Application configuration using Pydantic Settings.
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # App
    app_name: str = "PromptExtractor"
    debug: bool = False
    api_version: str = "v1"
    
    # Supabase
    supabase_url: str
    supabase_anon_key: str
    supabase_service_key: str
    
    # Gemini AI
    gemini_api_key: str
    
    # OpenRouter AI
    openrouter_api_key: str | None = None
    
    # Stripe
    stripe_secret_key: str
    stripe_webhook_secret: str
    stripe_price_id_starter: str = ""
    stripe_price_id_pro: str = ""
    
    # Redis (for background tasks)
    redis_url: str = "redis://localhost:6379/0"
    
    # Storage
    max_video_size_mb: int = 500
    allowed_video_types: list[str] = ["video/mp4", "video/quicktime", "video/webm"]
    
    # Credits
    free_credits: int = 3
    starter_credits: int = 50
    pro_credits: int = 200
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
