from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SECRET_KEY: str = "CAPOEIRA_SUPER_SECRET"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24
    DATABASE_URL: str = "sqlite:///./capoeira.db"

    class Config:
        env_file = ".env"


settings = Settings()
