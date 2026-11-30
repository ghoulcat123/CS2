from pathlib import Path

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url

ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="CS2_", env_file=ROOT / ".env", extra="ignore", hide_input_in_errors=True
    )
    api_token: SecretStr
    database_url: SecretStr
    refresh_seconds: int = Field(default=21600, ge=3600, le=604800)
    stale_seconds: int = Field(default=43200, ge=3600, le=1209600)

    @field_validator("database_url")
    @classmethod
    def local_database(cls, value: SecretStr) -> SecretStr:
        try:
            url = make_url(value.get_secret_value())
            if (
                url.drivername != "postgresql+psycopg"
                or url.host not in {"127.0.0.1", "localhost", "::1"}
                or url.query
            ):
                raise ValueError
        except Exception:
            raise ValueError("Only local PostgreSQL configuration is supported") from None
        return value

    @field_validator("api_token")
    @classmethod
    def validate_token(cls, value: SecretStr) -> SecretStr:
        token = value.get_secret_value()
        if len(token) < 32 or "replace" in token.lower():
            raise ValueError("API token must be a new random secret of at least 32 characters")
        return value
