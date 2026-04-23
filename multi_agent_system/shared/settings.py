from __future__ import annotations

from functools import lru_cache
from typing import Optional

from pydantic import AnyUrl, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration object for the multi-agent system."""

    model_config = SettingsConfigDict(
        env_file=[".env", "../.env", "multi_agent_system/.env"],
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # Core LLM / orchestrator settings
    openai_api_key: str = Field(..., alias="OPENAI_API_KEY")
    orchestrator_model: str = Field("gpt-4o-mini", alias="ORCHESTRATOR_MODEL")
    orchestrator_temperature: float = Field(0.0, alias="ORCHESTRATOR_TEMPERATURE")

    # Feature flags
    enable_whatsapp: bool = Field(False, alias="ENABLE_WHATSAPP")
    enable_como_crm: bool = Field(False, alias="ENABLE_COMO_CRM")

    # WhatsApp / Meta Business Platform
    whatsapp_verify_token: Optional[str] = Field(None, alias="WHATSAPP_VERIFY_TOKEN")
    whatsapp_access_token: Optional[str] = Field(None, alias="WHATSAPP_ACCESS_TOKEN")
    whatsapp_phone_number_id: Optional[str] = Field(None, alias="WHATSAPP_PHONE_NUMBER_ID")
    whatsapp_api_base_url: AnyUrl = Field(
        "https://graph.facebook.com/v20.0", alias="WHATSAPP_API_BASE_URL"
    )

    # Como CRM
    como_api_base_url: Optional[AnyUrl] = Field(None, alias="COMO_API_BASE_URL")
    como_api_key: Optional[str] = Field(None, alias="COMO_API_KEY")

    # Observability / storage
    trace_sample_rate: float = Field(0.1, alias="TRACE_SAMPLE_RATE")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached Settings instance."""

    return Settings()

