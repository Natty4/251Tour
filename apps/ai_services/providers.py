"""AI provider implementations with dynamic switching."""
import logging
from abc import ABC, abstractmethod
from typing import Optional

from django.conf import settings

logger = logging.getLogger("Tour251")


class BaseAIProvider(ABC):
    """Abstract base class for AI providers."""

    @abstractmethod
    def generate_content(self, prompt: str, max_tokens: int = 500) -> str:
        """Generate content from a prompt."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if the provider is configured and available."""
        pass


class OpenAIProvider(BaseAIProvider):
    """OpenAI GPT provider."""

    def __init__(self):
        self.api_key = getattr(settings, "OPENAI_API_KEY", "")
        self.client = None
        if self.api_key:
            try:
                import openai
                self.client = openai.OpenAI(api_key=self.api_key)
            except ImportError:
                logger.warning("OpenAI package not installed")

    def is_available(self) -> bool:
        return self.client is not None

    def generate_content(self, prompt: str, max_tokens: int = 500) -> str:
        if not self.is_available():
            raise ValueError("OpenAI provider not available")

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a helpful travel assistant."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=max_tokens,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI API error: {str(e)}")
            raise


class GeminiProvider(BaseAIProvider):
    """Google Gemini provider."""

    def __init__(self):
        self.api_key = getattr(settings, "GEMINI_API_KEY", "")
        self.model = None
        if self.api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                self.model = genai.GenerativeModel("gemini-pro")
            except ImportError:
                logger.warning("Google Generative AI package not installed")

    def is_available(self) -> bool:
        return self.model is not None

    def generate_content(self, prompt: str, max_tokens: int = 500) -> str:
        if not self.is_available():
            raise ValueError("Gemini provider not available")

        try:
            response = self.model.generate_content(
                prompt,
                generation_config={"max_output_tokens": max_tokens, "temperature": 0.7}
            )
            return response.text
        except Exception as e:
            logger.error(f"Gemini API error: {str(e)}")
            raise


class XAIProvider(BaseAIProvider):
    """XAI (xAI/Grok) provider."""

    def __init__(self):
        self.api_key = getattr(settings, "XAI_API_KEY", "")
        self.client = None
        if self.api_key:
            try:
                import openai
                self.client = openai.OpenAI(
                    api_key=self.api_key,
                    base_url="https://api.x.ai/v1"
                )
            except ImportError:
                logger.warning("OpenAI package not installed for XAI")

    def is_available(self) -> bool:
        return self.client is not None

    def generate_content(self, prompt: str, max_tokens: int = 500) -> str:
        if not self.is_available():
            raise ValueError("XAI provider not available")

        try:
            response = self.client.chat.completions.create(
                model="grok-beta",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"XAI API error: {str(e)}")
            raise


class AIProviderFactory:
    """Factory to get the appropriate AI provider."""

    PROVIDERS = {
        "openai": OpenAIProvider,
        "gemini": GeminiProvider,
        "xai": XAIProvider,
    }

    @classmethod
    def get_provider(cls, provider_name: Optional[str] = None) -> BaseAIProvider:
        """Get AI provider by name or default."""
        provider_name = provider_name or getattr(settings, "DEFAULT_AI_PROVIDER", "openai")

        provider_class = cls.PROVIDERS.get(provider_name.lower())
        if not provider_class:
            raise ValueError(f"Unknown AI provider: {provider_name}")

        provider = provider_class()
        if not provider.is_available():
            # Fallback to any available provider
            for name, p_class in cls.PROVIDERS.items():
                fallback = p_class()
                if fallback.is_available():
                    logger.info(f"Falling back to AI provider: {name}")
                    return fallback
            raise ValueError("No AI providers available. Check your API keys.")

        return provider

    @classmethod
    def list_available_providers(cls):
        """List all available providers."""
        available = []
        for name, p_class in cls.PROVIDERS.items():
            provider = p_class()
            if provider.is_available():
                available.append(name)
        return available
