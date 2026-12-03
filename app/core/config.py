from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    POSTGRES_USER: str = 'postgres'
    POSTGRES_PASSWORD: str
    POSTGRES_HOST: str = '127.0.0.1'
    POSTGRES_PORT: int = 5439
    POSTGRES_DB: str = 'todo_db'

    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    @property
    def DATABASE_URL(self):
        return f'postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}'

    model_config = SettingsConfigDict(
        env_file='app/.env',
        env_file_encoding='utf-8',
        extra='ignore'
    )

    REDIS_URL: str = "redis://127.0.0.1:6379/0"
    TASKS_CACHE_TTL_SECONDS: int = 60

    RABBITMQ_URL: str = "amqp://guest:guest@127.0.0.1:5672/"
    CORS_ORIGINS: str = "http://localhost:3000"

    @property
    def cors_origins(self) -> list[str]:
        return [item.strip() for item in self.CORS_ORIGINS.split(",") if item.strip()]
    

settings = Settings()