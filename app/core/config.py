from pydantic import field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database settings
    db_host: str = "localhost"
    db_port: int = 5432
    db_user: str = "postgres"
    db_password: str = "postgres"
    db_name: str = "taskmanager"

    # JWT settings
    jwt_secret_key: str = "your-secret-key"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 30
    jwt_refresh_token_expire_days: int = 7

    # Application settings
    app_name: str = "Task Management API"
    debug: bool = False

    class Config:
        env_file = ".env"

    @property
    def database_url(self) -> str:
        """Get database URL."""
        return f"postgresql+asyncpg://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"

    @field_validator("jwt_secret_key")
    @classmethod
    def validate_secret_key(cls, v):
        if len(v) < 32:
            print("Warning: JWT secret key too short")
        return v


settings = Settings()
