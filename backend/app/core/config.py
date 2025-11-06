from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    DATABASE_URL: str
    JWT_SECRET: str
    ACCESS_TTL_MIN: int = 15
    REFRESH_TTL_DAYS: int = 7
    CORS_ORIGINS: str = "http://localhost:4200"
    
    # Google OAuth settings
    GOOGLE_CLIENT_ID: str = "********"
    GOOGLE_CLIENT_SECRET: str = "******"
    GOOGLE_REDIRECT_URI: str = "http://localhost:4201/auth/google/callback"
    
    # Also update CORS to include both ports
    CORS_ORIGINS = "http://localhost:4200,http://localhost:4201"

    class Config:
        env_file = ".env"
        case_sensitive = True
    
    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]


settings = Settings()
