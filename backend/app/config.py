from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / '.env', extra='ignore')
    db_host: str = '127.0.0.1'
    db_port: int = 3307
    db_name: str = 'healthnote'
    db_user: str = 'healthnote'
    db_password: str = ''
    ai_provider: str = Field(default='demo', pattern='^(demo|gemini)$')
    gemini_api_key: str = ''
    gemini_model: str = 'gemini-3.5-flash-lite'
    ai_timeout_seconds: float = Field(default=30, ge=1, le=120)

    @property
    def database_url(self):
        return URL.create('mysql+pymysql', username=self.db_user, password=self.db_password,
                          host=self.db_host, port=self.db_port, database=self.db_name,
                          query={'charset': 'utf8mb4'})


@lru_cache
def get_settings():
    return Settings()
