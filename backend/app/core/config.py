from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict

Mode = Literal["local", "vps", "enterprise"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)

    app_name: str = "OpenClaw Control Panel"
    mode: Mode = "local"
    host: str = "0.0.0.0"
    port: int = 8080
    log_level: str = "INFO"

    sqlite_path: str = "./data/openclaw.db"
    postgres_dsn: str = "postgresql+psycopg://openclaw:openclaw@postgres:5432/openclaw"
    redis_url: str = "redis://redis:6379/0"

    jwt_secret: SecretStr = Field(default="change-me-in-prod", min_length=16)
    jwt_algorithm: str = "HS256"
    jwt_exp_minutes: int = 120

    bootstrap_admin_username: str = "admin"
    bootstrap_admin_password: SecretStr = Field(default="admin12345", min_length=8)

    allowed_command_prefixes: list[str] = ["python", "pip", "openclaw", "bash"]
    openclaw_root: str = "./runtime/openclaw"
    backup_root: str = "./runtime/backups"
    max_log_lines: int = 2000

    rate_limit_per_minute: int = 120
    tenant_isolation: bool = False

    @computed_field
    @property
    def database_url(self) -> str:
        return self.postgres_dsn if self.mode == "enterprise" else f"sqlite+pysqlite:///{self.sqlite_path}"

    @computed_field
    @property
    def use_redis(self) -> bool:
        return self.mode == "enterprise"

    @computed_field
    @property
    def use_celery(self) -> bool:
        return self.mode == "enterprise"

    @computed_field
    @property
    def multi_tenant_enabled(self) -> bool:
        return self.mode == "enterprise"


@lru_cache
def get_settings() -> Settings:
    return Settings()
