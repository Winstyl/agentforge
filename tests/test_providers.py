import pytest
import os
from agentforge.config import load_config, AgentConfig
from agentforge.providers.base import OpenAICompatibleProvider, OllamaCompatibleProvider, ModelResponse

@pytest.fixture
def mock_openai_config():
    return AgentConfig(
        name="test",
        description="test",
        system_instructions="test",
        provider=type('obj', (object,), {
            'type': 'openai',
            'base_url': 'https://api.openai.com/v1',
            'model_name': 'gpt-3.5-turbo',
            'api_key_env': 'TEST_KEY'
        }),
        temperature=0.7,
        max_tokens=1024,
        tools=[]
    )

@pytest.mark.asyncio
async def test_openai_provider_error(mock_openai_config):
    provider = OpenAICompatibleProvider(mock_openai_config)
    with pytest.raises(RuntimeError, match="OpenAI provider error"):
        await provider.chat([{"role": "user", "content": "hi"}])

@pytest.mark.asyncio
async def test_ollama_provider_error():
    from pydantic import BaseModel
    class MockConfig(BaseModel):
        type: str = "ollama"
        base_url: str = "http://localhost:11434"
        model_name: str = "llama3"
        temperature: float = 0.7
        max_tokens: int = 1024

    provider = OllamaCompatibleProvider(MockConfig())
    with pytest.raises(RuntimeError, match="Ollama provider error"):
        await provider.chat([{"role": "user", "content": "hi"}])
