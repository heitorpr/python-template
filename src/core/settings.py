from pydantic import Field, PostgresDsn, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


def _required_secret(env_var: str) -> str:
    """Secrets have no in-code default: a missing or empty value fails startup."""
    raise RuntimeError(f"{env_var} is required but not set; provide it via the environment")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="APP_",
        extra="ignore",
        env_ignore_empty=True,
        case_sensitive=False,
        populate_by_name=True,
    )

    # Database
    db_user: str = Field(default="postgres", title="Database user")
    db_name: str = Field(default="app", title="Database name")
    db_host: str = Field(default="localhost", title="Database host")
    db_port: int = Field(default=5432, title="Database port")
    db_password: str = Field(
        default_factory=lambda: _required_secret("APP_DB_PASSWORD"),
        title="Database password",
    )
    db_pool_size: int = Field(default=10, title="Database pool size")

    # Api
    timestamp_signing_threshold: int = Field(default=120000, title="Timestamp signing threshold")
    secret_key: str = Field(
        default_factory=lambda: _required_secret("APP_SECRET_KEY"),
        title="Secret key for signing",
    )

    # Observability
    sentry_dsn: str = Field(default="", title="Sentry DSN; empty disables Sentry")

    # App
    debug: bool = Field(default=True, title="Debug mode")
    name: str = Field(default="python_template", title="App name")
    namespace: str = Field(default="personal", title="App namespace")

    @computed_field
    @property
    def db_dsn_sync(self) -> str:
        return str(
            PostgresDsn.build(
                scheme="postgresql+psycopg",
                username=self.db_user,
                password=self.db_password,
                host=self.db_host,
                port=self.db_port,
                path=self.db_name,
            )
        )

    @computed_field
    @property
    def db_dsn_async(self) -> str:
        return str(
            PostgresDsn.build(
                scheme="postgresql+asyncpg",
                username=self.db_user,
                password=self.db_password,
                host=self.db_host,
                port=self.db_port,
                path=self.db_name,
            )
        )


settings = Settings()
