import asyncio
import time
from typing import List, Dict, Any, Optional
from pathlib import Path

from agentforge.config import AgentConfig, load_config
from agentforge.providers.base import BaseProvider, OpenAICompatibleProvider, OllamaCompatibleProvider, ModelResponse
from agentforge.tools.registry import registry
from agentforge.logging.execution import Logger, ExecutionLog

class AgentEngine:
    def __init__(self, config_path: str):
        self.config = load_config(config_path)
        self.logger = Logger()
        self.provider = self._init_provider()

    def _init_provider(self) -> BaseProvider:
        p_cfg = self.config.provider
        if p_cfg.type == "openai":
            return OpenAICompatibleProvider(p_cfg)
        elif p_cfg.type == "ollama":
            return OllamaCompatibleProvider(p_cfg)
        else:
            raise ValueError(f"Unsupported provider type: {p_cfg.type}")

    def _get_tools_for_model(self) -> List[Dict[str, Any]]:
        # Only return tools that are explicitly enabled in the config
        enabled_tool_names = self.config.tools
        available_tools = registry.list_tools()

        model_tools = []
        for tool_info in available_tools:
            if tool_info["name"] in enabled_tool_names:
                model_tools.append({
                    "type": "function",
                    "function": {
                        "name": tool_info["name"],
                        "description": tool_info["description"],
                        "parameters": {
                            "type": "object",
                            "properties": tool_info["parameters"],
                            "required": [] # Simplified for MVP
                        }
                    }
                })
        return model_tools

    async def run(self, task: str) -> str:
        start_time = time.time()
        success = False
        error_msg = None

        messages = [
            {"role": "system", "content": self.config.system_instructions},
            {"role": "user", "content": task}
        ]

        tools = self._get_tools_for_model()

        try:
            # Initial request
            response = await self.provider.chat(messages, tools=tools if tools else None)

            # Handle tool calls if any
            if response.tool_calls:
                for tc in response.tool_calls:
                    tool_name = tc["function"]["name"]
                    tool_args = json.loads(tc["function"]["arguments"])

                    # Execute tool
                    tool_result = registry.execute(tool_name, tool_args)

                    # Add tool response to messages
                    messages.append({"role": "assistant", "content": response.content, "tool_calls": response.tool_calls})
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "name": tool_name,
                        "content": str(tool_result)
                    })

                # Get final response after tool execution
                response = await self.provider.chat(messages, tools=tools if tools else None)

            success = True
            final_content = response.content

        except Exception as e:
            error_msg = str(e)
            final_content = f"Error: {error_msg}"
            raise e
        finally:
            duration = time.time() - start_time
            self.logger.log_execution(ExecutionLog(
                agent_name=self.config.name,
                task=task,
                provider=self.config.provider.type,
                model=self.config.provider.model_name,
                start_time=datetime.now().isoformat(),
                duration=duration,
                success=success,
                error_details=error_msg
            ))

        return final_content

import json
from datetime import datetime
