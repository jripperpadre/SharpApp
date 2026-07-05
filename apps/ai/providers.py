"""Provider adapters for AI text generation."""
from dataclasses import dataclass
from typing import Any, Protocol

import httpx

from apps.ai.crypto import decrypt_api_key
from apps.ai.models import AIEmployee, AIProvider


class AIProviderError(RuntimeError):
    """Raised when an upstream AI provider request fails."""


@dataclass(frozen=True)
class AIResponse:
    """Normalized response returned by every provider adapter."""

    text: str
    raw: dict[str, Any]


class ProviderAdapter(Protocol):
    """Common provider adapter interface."""

    def generate(self, *, employee: AIEmployee, prompt: str) -> AIResponse:
        """Generate text for an employee prompt."""


class BaseHTTPAdapter:
    """Shared HTTP behavior for provider adapters."""

    timeout_seconds = 60.0

    def __init__(self, provider: AIProvider):
        self.provider = provider
        self.api_key = decrypt_api_key(provider.encrypted_api_key)

    def _post(self, url: str, *, headers: dict[str, str], json: dict[str, Any]) -> dict[str, Any]:
        try:
            response = httpx.post(url, headers=headers, json=json, timeout=self.timeout_seconds)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as exc:
            raise AIProviderError(f"{self.provider.provider} request failed: {exc}") from exc


class OpenAIAdapter(BaseHTTPAdapter):
    """Adapter for OpenAI Responses API."""

    endpoint = "https://api.openai.com/v1/responses"

    def generate(self, *, employee: AIEmployee, prompt: str) -> AIResponse:
        payload = {
            "model": employee.model_name,
            "instructions": employee.system_instructions,
            "input": prompt,
            "temperature": float(employee.temperature),
        }
        data = self._post(
            self.endpoint,
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
            json=payload,
        )
        text = data.get("output_text", "")
        return AIResponse(text=text, raw=data)


class AnthropicAdapter(BaseHTTPAdapter):
    """Adapter for Anthropic Messages API."""

    endpoint = "https://api.anthropic.com/v1/messages"
    anthropic_version = "2023-06-01"

    def generate(self, *, employee: AIEmployee, prompt: str) -> AIResponse:
        payload = {
            "model": employee.model_name,
            "max_tokens": 1024,
            "system": employee.system_instructions,
            "temperature": float(employee.temperature),
            "messages": [{"role": "user", "content": prompt}],
        }
        data = self._post(
            self.endpoint,
            headers={
                "x-api-key": self.api_key,
                "anthropic-version": self.anthropic_version,
                "Content-Type": "application/json",
            },
            json=payload,
        )
        blocks = data.get("content", [])
        text = "".join(block.get("text", "") for block in blocks if block.get("type") == "text")
        return AIResponse(text=text, raw=data)


class GeminiAdapter(BaseHTTPAdapter):
    """Adapter for Google Gemini generateContent API."""

    endpoint_template = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    def generate(self, *, employee: AIEmployee, prompt: str) -> AIResponse:
        url = f"{self.endpoint_template.format(model=employee.model_name)}?key={self.api_key}"
        payload = {
            "systemInstruction": {"parts": [{"text": employee.system_instructions}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": float(employee.temperature)},
        }
        data = self._post(url, headers={"Content-Type": "application/json"}, json=payload)
        candidates = data.get("candidates", [])
        parts = candidates[0].get("content", {}).get("parts", []) if candidates else []
        text = "".join(part.get("text", "") for part in parts)
        return AIResponse(text=text, raw=data)


def adapter_for_provider(provider: AIProvider) -> ProviderAdapter:
    """Return the adapter implementation for a configured provider."""
    adapters = {
        AIProvider.Provider.OPENAI: OpenAIAdapter,
        AIProvider.Provider.ANTHROPIC: AnthropicAdapter,
        AIProvider.Provider.GOOGLE: GeminiAdapter,
    }
    adapter_class = adapters.get(provider.provider)
    if adapter_class is None:
        raise AIProviderError(f"Unsupported AI provider: {provider.provider}")
    return adapter_class(provider)
