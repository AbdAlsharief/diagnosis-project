"""Configuration management using pydantic-settings."""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    DATABASE_URL: str
    OLLAMA_URL: str
    OLLAMA_MODEL: str
    CORS_ORIGINS: str
    API_TIMEOUT: int = 120
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Parse CORS_ORIGINS string into a list."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]
    
    class Config:
        env_file = "backend/.env"
        case_sensitive = True


# Create global settings instance
settings = Settings()
