from typing import Any, Dict, List, Callable, Optional
import inspect
import json
from pydantic import BaseModel, Field

class Tool(BaseModel):
    name: str
    description: str
    func: Callable
    parameters: Dict[str, Any]

class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, Tool] = {}

    def register(self, name: str, description: str):
        """Decorator to register a tool."""
        def decorator(func: Callable):
            self._register_func(name, description, func)
            return func
        return decorator

    def _register_func(self, name: str, description: str, func: Callable):
        # Basic argument validation using inspection
        sig = inspect.signature(func)
        parameters = {}
        for param_name, param in sig.parameters.items():
            parameters[param_name] = {
                "type": str(param.annotation.__name__) if hasattr(param.annotation, "__name__") else "any",
                "default": param.default if param.default is not inspect.Parameter.empty else None
            }

        self._tools[name] = Tool(
            name=name,
            description=description,
            func=func,
            parameters=parameters
        )

    def get_tool(self, name: str) -> Optional[Tool]:
        return self._tools.get(name)

    def list_tools(self) -> List[Dict[str, Any]]:
        return [
            {
                "name": t.name,
                "description": t.description,
                "parameters": t.parameters
            }
            for t in self._tools.values()
        ]

    def execute(self, name: str, args: Dict[str, Any]) -> Any:
        tool = self.get_tool(name)
        if not tool:
            raise ValueError(f"Tool '{name}' not found.")

        # Basic validation could be added here
        return tool.func(**args)

registry = ToolRegistry()
