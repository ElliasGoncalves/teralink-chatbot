from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    openai_api_key: str = ""
    model_name: str = "gpt-6-luna"
    app_env: str = "development"

    class Config:
        env_file = ".env"


settings = Settings()