"""LLM provider factory — creates Gemini or OpenAI LLM instances."""

import logging
from typing import Optional

from langchain_core.language_models import BaseChatModel

from app.config import settings
from app.services.profile_service import profile_service

logger = logging.getLogger(__name__)


def get_llm(
    provider: str = None,
    model: str = None,
    temperature: float = 0.3,
    max_tokens: int = 4096,
) -> BaseChatModel:
    """
    Create an LLM instance for the specified provider.

    Args:
        provider: "gemini" or "openai". Defaults to settings.default_llm_provider.
        model: Model name override. Uses default from settings if not specified.
        temperature: Sampling temperature.
        max_tokens: Maximum output tokens.

    Returns:
        A LangChain chat model instance.

    Raises:
        ValueError: If the requested provider's API key is not configured.
    """
    # Default provider comes from local settings if not specified
    if not provider:
        user_settings = profile_service.get_settings()
        provider = user_settings.get("llm_provider", "ollama")

    if provider == "ollama":
        return _get_ollama_llm(model, temperature, max_tokens)
    elif provider == "gemini":
        return _get_gemini_llm(model, temperature, max_tokens)
    elif provider == "openai":
        return _get_openai_llm(model, temperature, max_tokens)
    else:
        raise ValueError(f"Unknown LLM provider: {provider}. Use 'ollama', 'gemini' or 'openai'.")


def get_vision_llm(
    provider: str = None,
    temperature: float = 0.3,
) -> BaseChatModel:
    """
    Create a vision-capable LLM for figure analysis.

    Args:
        provider: "gemini" or "openai".
        temperature: Sampling temperature.

    Returns:
        A multimodal LangChain chat model instance.
    """
    # Default provider comes from local settings if not specified
    if not provider:
        user_settings = profile_service.get_settings()
        provider = user_settings.get("llm_provider", "ollama")

    if provider == "ollama":
        return _get_ollama_llm(model, temperature, max_tokens=2048)
    elif provider == "gemini":
        model = settings.gemini_vision_model
        return _get_gemini_llm(model, temperature, max_tokens=2048)
    elif provider == "openai":
        model = settings.openai_vision_model
        return _get_openai_llm(model, temperature, max_tokens=2048)
    else:
        raise ValueError(f"Unknown LLM provider: {provider}")


def get_available_providers() -> list[str]:
    """Return list of providers with valid API keys."""
    providers = []
    if settings.google_api_key:
        providers.append("gemini")
    if settings.openai_api_key:
        providers.append("openai")
    return providers


def _get_gemini_llm(
    model: str = None,
    temperature: float = 0.3,
    max_tokens: int = 4096,
) -> BaseChatModel:
    """Create a Google Gemini LLM instance via LangChain."""
    if not settings.google_api_key:
        raise ValueError("GOOGLE_API_KEY not configured. Set it in your .env file.")

    from langchain_google_genai import ChatGoogleGenerativeAI

    model_name = model or settings.gemini_model
    logger.info(f"Creating Gemini LLM: {model_name}")

    return ChatGoogleGenerativeAI(
        model=model_name,
        google_api_key=settings.google_api_key,
        temperature=temperature,
        max_output_tokens=max_tokens,
        convert_system_message_to_human=True,
    )


def _get_openai_llm(
    model: str = None,
    temperature: float = 0.3,
    max_tokens: int = 4096,
) -> BaseChatModel:
    """Create an OpenAI LLM instance via LangChain."""
    if not settings.openai_api_key:
        raise ValueError("OPENAI_API_KEY not configured. Set it in your .env file.")

    from langchain_openai import ChatOpenAI

    model_name = model or settings.openai_model
    logger.info(f"Creating OpenAI LLM: {model_name}")

    return ChatOpenAI(
        model=model_name,
        api_key=settings.openai_api_key,
        temperature=temperature,
        max_tokens=max_tokens,
    )


def _get_ollama_llm(
    model: str = None,
    temperature: float = 0.3,
    max_tokens: int = 4096,
) -> BaseChatModel:
    """Create a local Ollama LLM instance via LangChain."""
    from langchain_ollama import ChatOllama
    
    model_name = model or profile_service.get_settings().get("default_model", "llama3.2")
    logger.info(f"Creating Ollama LLM: {model_name} at {settings.ollama_base_url}")

    return ChatOllama(
        model=model_name,
        base_url=settings.ollama_base_url,
        temperature=temperature,
        num_predict=max_tokens,
    )
