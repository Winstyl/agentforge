from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import httpx

class ModelResponse(BaseModel):
    content: str
    tool_calls: Optional[List[Dict[str, Any]]] = None

class BaseProvider(ABC):
    def __init__(self, config: Any):
        self.config = config

    @abstractmethod
    async def chat(self, messages: List[Dict[str, Any]], tools: Optional[List[Dict[str, Any]]] = None) -> ModelResponse:
        pass

class OpenAICompatibleProvider(BaseProvider):
    async def chat(self, messages: List[Dict[str, Any]], tools: Optional[List[Dict[str, Any]]] = None) -> ModelResponse:
        import os
        api_key = os.getenv(self.config.api_key_env) if self.config.api_key_env else None

        headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}

        payload = {
            "model": self.config.model_name,
            "messages": messages,
            "temperature": getattr(self.config, 'temperature', 0.7),
            "max_tokens": getattr(self.config, 'max_tokens', 1024),
        }

        if tools:
            payload["tools"] = tools

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{self.config.base_url}/chat/completions",
                    json=payload,
                    headers=headers,
                    timeout=30.0
                )
                response.raise_for_status()
                data = response.json()

                choice = data['choices'][0]['message']
                content = choice.get('content', '')
                tool_calls = []

                if 'tool_calls' in choice:
                    for tc in choice['tool_calls']:
                        tool_calls.append({
                            "id": tc['id'],
                            "type": "function",
                            "function": {
                                "name": tc['function']['name'],
                                "arguments": tc['function']['arguments']
                            }
                        })

                return ModelResponse(content=content, tool_calls=tool_calls if tool_calls else None)
            except Exception as e:
                raise RuntimeError(f"OpenAI provider error: {str(e)}")

class OllamaCompatibleProvider(BaseProvider):
    async def chat(self, messages: List[Dict[str, Any]], tools: Optional[List[Dict[str, Any]]] = None) -> ModelResponse:
        # Simplified Ollama implementation for MVP
        # Ollama's API is slightly different, but we'll aim for a compatible structure
        async with httpx.AsyncClient() as client:
            try:
                payload = {
                    "model": self.config.model_name,
                    "messages": messages,
                    "options": {
                        "temperature": getattr(self.config, 'temperature', 0.7),
                        "num_predict": getattr(self.config, 'max_tokens', 1024),
                    }
                }

                response = await client.post(
                    f"{self.config.base_url}/api/chat",
                    json=payload,
                    timeout=30.0
                )
                response.raise_for_status()
                data = response.json()

                # Ollama returns a single message in the response
                message = data.get('message', {})
                content = message.get('content', '')

                # Ollama tool support is evolving, for MVP we'll focus on content
                return ModelResponse(content=content)
            except Exception as e:
                raise RuntimeError(f"Ollama provider error: {str(e)}")
