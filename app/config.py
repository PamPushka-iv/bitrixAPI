from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_name: str = "Bitrix24TaskViewer"
    debug: bool = False
    secret_key: str = "change-me"

    bitrix24_webhook_url: str = ""

    postgres_user: str = "myuser"
    postgres_password: str = "changeme"
    postgres_db: str = "mydb"
    postgres_host: str = "postgres"
    postgres_port: int = 5432

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    redis_url: str = "redis://redis:6379/0"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}

settings = Settings()