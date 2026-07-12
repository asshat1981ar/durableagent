import pytest

from durableagent.llm import LLMRouter, MockLLMProvider, OpenAIProvider


@pytest.mark.asyncio
async def test_mock_provider():
    provider = MockLLMProvider({"hello": "Hi there"})
    result = await provider.complete("sys", [{"role": "user", "content": "hello"}])
    assert result["text"] == "Hi there"
    assert len(provider.calls) == 1


@pytest.mark.asyncio
async def test_router_uses_first_available():
    router = LLMRouter(
        [MockLLMProvider({"test": "ok"}), MockLLMProvider({"test": "fallback"})]
    )
    result = await router.complete("sys", [{"role": "user", "content": "test"}])
    assert result["text"] == "ok"


@pytest.mark.asyncio
async def test_router_skips_unavailable():
    unavailable = OpenAIProvider(api_key="", base_url="")
    fallback = MockLLMProvider({"test": "fallback"})
    router = LLMRouter([unavailable, fallback])
    result = await router.complete("sys", [{"role": "user", "content": "test"}])
    assert result["text"] == "fallback"


def test_openai_availability():
    assert OpenAIProvider("key", "https://api.openai.com").is_available()
    assert not OpenAIProvider("", "").is_available()
