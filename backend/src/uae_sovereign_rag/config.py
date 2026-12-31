from functools import lru_cache
from typing import Literal

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "uae-sovereign-rag"
    environment: Literal["local", "staging", "prod"] = "local"

    # Adapters default to mock so local dev works offline without cloud secrets
    auth_mode: Literal["mock", "entra"] = "mock"
    graph_mode: Literal["mock", "real"] = "mock"
    ocr_mode: Literal["mock", "azure"] = "mock"
    search_mode: Literal["mock", "azure"] = "mock"
    llm_mode: Literal["mock", "azure"] = "mock"

    # Residency guardrail: only UAE Azure regions are permitted
    azure_region: Literal["uaenorth", "uaecentral"] = "uaenorth"
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/uae_rag"

    @model_validator(mode="after")
    def block_mock_auth_in_prod(self) -> "Settings":
        if self.environment == "prod" and self.auth_mode == "mock":
            raise ValueError("AUTH_MODE='mock' is forbidden when ENVIRONMENT='prod'")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
