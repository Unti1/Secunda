from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    ROOT_PATH: Path = Path(__file__).parent.parent.parent
    HOST: str = "localhost"
    PORT: int = 8000
    
    DEBUG: bool = False
    APP_NAME: str

    # Internal API security
    INTERNAL_API_SECRET: str = "your-secret-internal-api-token-change-in-production"

    # database settings
    DB_USER: str
    DB_PASSWORD: str
    DB_NAME: str
    DB_HOST: str
    DB_PORT: str

    DATABASE_SQLITE: str = "sqlite+aiosqlite:///data/sqlite3"
    
    API_KEY: str

    DTFORMAT: str = "%d.%m.%Y %H:%M"
    DEFAULT_REGION: str = "RU"

    
    model_config = SettingsConfigDict(
        env_file=ROOT_PATH / ".env", env_file_encoding="utf-8"
    )

    def get_db_url(self):
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"


settings = Settings()
