"""Configuración centralizada de ClauseAI usando pydantic-settings."""

from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Lee configuración desde .env automáticamente."""

    # LLM
    llm_provider: str = Field(default="gemini", description="gemini | groq")
    google_api_key: str = Field(default="", description="API key de Google AI Studio")
    groq_api_key: str = Field(default="", description="API key de Groq")
    gemini_model: str = Field(default="gemini-1.5-flash")
    groq_model: str = Field(default="llama-3.1-70b-versatile")

    # App
    log_level: str = Field(default="INFO")
    max_contract_chars: int = Field(
        default=500_000,
        description="Límite de caracteres por contrato (Gemini soporta ~750k)",
    )

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}

    @property
    def active_model(self) -> str:
        return self.gemini_model if self.llm_provider == "gemini" else self.groq_model

    @property
    def active_api_key(self) -> str:
        return self.google_api_key if self.llm_provider == "gemini" else self.groq_api_key


# Instancia global — importar desde aquí en todo el proyecto
settings = Settings()
