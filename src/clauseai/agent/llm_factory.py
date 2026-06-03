"""
Factory para instanciar el LLM según la configuración.
Desacopla el agente del proveedor concreto.
"""

import logging
from functools import lru_cache
from langchain_core.language_models import BaseChatModel
from clauseai.config import settings

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_llm() -> BaseChatModel:
    """
    Retorna la instancia del LLM configurado.
    Cachea la instancia para no recrearla en cada llamada.
    """
    provider = settings.llm_provider.lower()

    if provider == "gemini":
        return _build_gemini()
    elif provider == "groq":
        return _build_groq()
    else:
        raise ValueError(f"Proveedor LLM no soportado: '{provider}'. Usa 'gemini' o 'groq'.")


def _build_gemini() -> BaseChatModel:
    from langchain_google_genai import ChatGoogleGenerativeAI

    if not settings.google_api_key:
        raise EnvironmentError(
            "GOOGLE_API_KEY no configurada. "
            "Obtén tu key en https://aistudio.google.com/app/apikey"
        )

    logger.info(f"Usando Gemini: {settings.gemini_model}")
    return ChatGoogleGenerativeAI(
        model=settings.gemini_model,
        google_api_key=settings.google_api_key,
        temperature=0.1,  # Bajo para mayor consistencia en análisis legal
        convert_system_message_to_human=True,  # Gemini requiere esto
    )


def _build_groq() -> BaseChatModel:
    from langchain_groq import ChatGroq

    if not settings.groq_api_key:
        raise EnvironmentError(
            "GROQ_API_KEY no configurada. "
            "Obtén tu key en https://console.groq.com"
        )

    logger.info(f"Usando Groq: {settings.groq_model}")
    return ChatGroq(
        model=settings.groq_model,
        groq_api_key=settings.groq_api_key,
        temperature=0.1,
    )
