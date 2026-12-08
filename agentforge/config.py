from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Dict, Any
import yaml
import json
from pathlib import Path

class ToolConfig(BaseModel):
    name: str
    description: str

class ProviderConfig(BaseModel):
    type: str  # 'openai' or 'ollama'
    base_url: str
    model_name: str
    api_key_env: Optional[str] = None

class AgentConfig(BaseModel):
    model_config = ConfigDict(extra='allow')

    name: str
    description: str
    system_instructions: str
    provider: ProviderConfig
    temperature: float = 0.7
    max_tokens: int = 1024
    tools: List[str] = Field(default_factory=list)

def load_config(config_path: str) -> AgentConfig:
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    with open(path, 'r') as f:
        if path.suffix in ('.yaml', '.yml'):
            data = yaml.safe_load(f)
        elif path.suffix == '.json':
            data = json.load(f)
        else:
            raise ValueError("Unsupported configuration format. Use YAML or JSON.")

    return AgentConfig(**data)
