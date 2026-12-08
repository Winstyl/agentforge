import pytest
import asyncio
from unittest.mock import MagicMock, patch
from agentforge.config import load_config, AgentConfig
from agentforge.tools.registry import registry
from agentforge.engine import AgentEngine

# Mock data
MOCK_CONFIG_YAML = """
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
"""

@pytest.fixture
def mock_config_file(tmp_path):
    config_file = tmp_path / "agent.yaml"
    config_file.write_text(MOCK_CONFIG_YAML)
    return str(config_file)

def test_load_config(mock_config_file):
    config = load_config(mock_config_file)
    assert config.name == "test_agent"
    assert config.provider.type == "openai"

def test_tool_registration():
    @registry.register("add", "Adds two numbers")
    def add(a: int, b: int) -> int:
        return a + b

    tool = registry.get_tool("add")
    assert tool is not None
    assert tool.name == "add"
    assert registry.execute("add", {"a": 5, "b": 3}) == 8

@pytest.mark.asyncio
async def test_engine_initialization(mock_config_file):
    engine = AgentEngine(mock_config_file)
    assert engine.config.name == "test_agent"
    assert engine.provider.config.model_name == "gpt-3.5-turbo"

@pytest.mark.asyncio
async def test_engine_run_error(mock_config_file):
    engine = AgentEngine(mock_config_file)

    # Mock the provider's chat method to raise an error
    with patch.object(engine.provider, 'chat', side_effect=Exception("API Error")):
        with pytest.raises(Exception) as excinfo:
            await engine.run("hello")
        assert "API Error" in str(excinfo.value)

def test_invalid_config_format(tmp_path):
    invalid_file = tmp_path / "agent.txt"
    invalid_file.write_text("not a yaml file")
    with pytest.raises(ValueError):
        load_config(str(invalid_file))
