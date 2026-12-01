from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    openai_api_key: str = ""
    model_name: str = "gpt-6-luna"
    stt_model: str = "gpt-4o-mini-transcribe"
    app_env: str = "development"


settings = Settings()