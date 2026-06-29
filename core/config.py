"""Application configuration settings."""
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, PostgresDsn, RedisDsn


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # Telegram Bot
    bot_token: str = Field(..., description="Telegram Bot API token")
    admin_ids: str = Field(..., description="Comma-separated admin Telegram IDs")
    
    # Database
    database_url: PostgresDsn = Field(..., description="PostgreSQL connection URL")
    database_echo: bool = Field(default=False, description="SQLAlchemy echo SQL queries")
    
    # Redis
    redis_url: RedisDsn = Field(..., description="Redis connection URL")
    
    # Application
    debug: bool = Field(default=False, description="Debug mode")
    log_level: str = Field(default="INFO", description="Logging level")
    timezone: str = Field(default="Asia/Tashkent", description="Application timezone")
    
    # Webhook (optional)
    webhook_enabled: bool = Field(default=False, description="Enable webhook mode")
    webhook_host: str = Field(default="", description="Webhook host URL")
    webhook_path: str = Field(default="/webhook", description="Webhook path")
    webhook_secret: str = Field(default="", description="Webhook secret token")
    
    # Rate Limiting
    rate_limit_messages: int = Field(default=20, description="Max messages per period")
    rate_limit_period: int = Field(default=60, description="Rate limit period in seconds")
    
    # Tournament Settings
    default_elo_start: int = Field(default=1000, description="Starting ELO rating")
    elo_k_factor: int = Field(default=32, description="ELO K-factor")
    screenshot_required: bool = Field(default=True, description="Require screenshots for matches")
    auto_reminder_enabled: bool = Field(default=True, description="Enable automatic reminders")
    
    # Channel Settings
    announcement_channel_id: int = Field(default=0, description="Main announcement channel ID")
    
    @property
    def admin_ids_list(self) -> List[int]:
        """Parse admin IDs from comma-separated string."""
        return [int(id_.strip()) for id_ in self.admin_ids.split(",") if id_.strip()]
    
    @property
    def database_url_str(self) -> str:
        """Get database URL as string."""
        return str(self.database_url)
    
    @property
    def redis_url_str(self) -> str:
        """Get Redis URL as string."""
        return str(self.redis_url)
    
    @property
    def webhook_url(self) -> str:
        """Get full webhook URL."""
        if not self.webhook_enabled:
            return ""
        return f"{self.webhook_host}{self.webhook_path}"


# Global settings instance
settings = Settings()
