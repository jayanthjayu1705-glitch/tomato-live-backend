from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str
    REDIS_URL: str
    JWT_SECRET: str = "tomato_super_secret_jwt_key_2026"
    WEBHOOK_SECRET: str = "whsec_aiopen_r2_test"
    ENABLE_EVAL_HOOKS: bool = True
    GEMINI_API_KEY: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()