# AgentForge

AgentForge is a lightweight, extensible Python framework for building, configuring, and executing AI agents with pluggable model providers and tools.

## Features

- **Simple to install**: Minimal dependencies.
- **Easy to configure**: Use YAML or JSON.
- **Model-provider independent**: Support for OpenAI-compatible and Ollama-compatible providers.
- **Extensible through tools**: Register your own Python functions as tools.
- **Transparent execution logs**: Track agent activity.
- **Developer-friendly CLI**: Manage agents and tasks from the terminal.

## Installation

```bash
pip install .
```

## Quick Start

1. **Initialize an agent**:
   ```bash
   agentforge init
   ```

2. **Configure your agent**:
   Edit the generated `agent.yaml`.

3. **Run your agent**:
   ```bash
   agentforge run --config agent.yaml --task "Hello, world!"
   ```

## License

MIT
