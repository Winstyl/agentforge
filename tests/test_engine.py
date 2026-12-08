import pytest
import os
from agentforge.config import load_config, AgentConfig
from agentforge.engine import AgentEngine
from agentforge.providers.base import OpenAICompatibleProvider, ModelResponse
from unittest.mock import AsyncMock, patch

@pytest.fixture
def mock_config_file(tmp_path):
    config_file = tmp_path / "agent.yaml"
    config_file.write_text("""
name: test_agent
description: test agent
system_instructions: you are a test assistant
provider:
  type: openai
  base_url: https://api.openai.com/v1
  model_name: gpt-3.5-turbo
  api_key_env: TEST_API_KEY
temperature: 0.7
max_tokens: 1024
tools: []
""")
    return str(config_file)

@pytest.mark.asyncio
async def test_engine_run_success(mock_config_file):
    engine = AgentEngine(mock_config_file)

    # Mock the provider's chat method
    mock_response = ModelResponse(content="Hello! How can I help you?")

    with patch.object(engine.provider, 'chat', new_callable=AsyncMock) as mock_chat:
        mock_chat.return_value = mock_response

        result = await engine.run("Hi")

        assert result == "Hello! How can I help you?"
        mock_chat.assert_called_once()

@pytest.mark.asyncio
async def test_engine_run_with_tool(mock_config_file):
    from agentforge.tools.registry import registry

    @registry.register("echo", "echoes input")
    def echo(text: str) -> str:
        return text

    engine = AgentEngine(mock_config_file)
    engine.config.tools = ["echo"]

    # First call returns a tool call
    first_response = ModelResponse(
        content="",
        tool_calls=[{
            "id": "call_123",
            "type": "function",
            "function": {
                "name": "echo",
                "arguments": '{"text": "hello world"}'
            }
        }]
    )
    # Second call returns the final answer
    second_response = ModelResponse(content="The echoed text is hello world")

    with patch.object(engine.provider, 'chat', new_callable=AsyncMock) as mock_chat:
        mock_chat.side_effect = [first_response, second_response]

        result = await engine.run("echo something")

        assert result == "The echoed text is hello world"
        assert mock_chat.call_count == 2
