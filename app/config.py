from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    API_ID: int
    API_HASH: str
    SESSION_STRING: str
    API_KEY: str


settings = Settings()
