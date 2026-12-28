from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    """This service's own settings. The model provider's settings are in llmkit."""

    model_config = SettingsConfigDict(env_file=".env", env_prefix="APP_", extra="ignore")

    model: str = "gpt-4o-mini"  # reads the papers


def get_app_settings() -> AppSettings:
    return AppSettings()
