from pydantic_settings import BaseSettings, SettingsConfigDict
# import os
# import python-dotenv
# python-dotenv.load_dotenv(".env")

class Settings(BaseSettings):
    APP_NAME: str = "AutonomIQ"
    APP_VERSION: str = "0.1.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

settings = Settings()
