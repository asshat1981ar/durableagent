from abc import ABC, abstractmethod
from typing import Any


class LLMProvider(ABC):
    """Abstract interface for reasoning/completion providers."""

    @abstractmethod
    async def complete(
        self, system: str, messages: list[dict[str, str]], **kwargs: Any
    ) -> dict[str, Any]:
        """Return a completion with text and optional tool-call request."""

    @abstractmethod
    def is_available(self) -> bool:
        """Return True if the provider is configured and reachable."""


class MockLLMProvider(LLMProvider):
    """Rule-based provider for testing and deterministic fallback."""

    def __init__(self, responses: dict[str, str] | None = None):
        self.responses = responses or {}
        self.calls: list[dict] = []

    async def complete(
        self, system: str, messages: list[dict[str, str]], **kwargs: Any
    ) -> dict[str, Any]:
        self.calls.append({"system": system, "messages": messages, "kwargs": kwargs})
        last = messages[-1]["content"] if messages else ""
        for key, response in self.responses.items():
            if key.lower() in last.lower():
                return {"text": response, "tool_call": None}
        return {"text": "Understood. Awaiting your instructions.", "tool_call": None}

    def is_available(self) -> bool:
        return True


class OpenAIProvider(LLMProvider):
    """OpenAI-compatible provider using httpx."""

    def __init__(self, api_key: str, base_url: str, model: str = "gpt-4o-mini"):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model

    async def complete(
        self, system: str, messages: list[dict[str, str]], **kwargs: Any
    ) -> dict[str, Any]:
        try:
            import httpx
        except ImportError as exc:
            return {"text": "", "error": f"httpx not installed: {exc}"}
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": [{"role": "system", "content": system}, *messages],
            **kwargs,
        }
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=60,
            )
        data = response.json()
        if response.status_code >= 400:
            return {"text": "", "error": data}
        choice = data.get("choices", [{}])[0]
        message = choice.get("message", {})
        return {
            "text": message.get("content", ""),
            "tool_call": message.get("tool_calls", [None])[0],
        }

    def is_available(self) -> bool:
        return bool(self.api_key and self.base_url)


class LLMRouter:
    """Try providers in order until one succeeds."""

    def __init__(self, providers: list[LLMProvider] | None = None):
        self.providers = providers or []

    def add(self, provider: LLMProvider) -> None:
        self.providers.append(provider)

    async def complete(
        self, system: str, messages: list[dict[str, str]], **kwargs: Any
    ) -> dict[str, Any]:
        for provider in self.providers:
            if not provider.is_available():
                continue
            result = await provider.complete(system, messages, **kwargs)
            if "error" not in result:
                return result
        return {"text": "", "error": "No LLM provider available"}
