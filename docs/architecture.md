# AgentForge

## Architecture

AgentForge is built on a modular architecture to ensure extensibility and simplicity.

### Core Components

1.  **Configuration (`config.py`)**: Uses Pydantic to validate agent and provider settings from YAML or JSON files.
2.  **Execution Engine (`engine.py`)**: The heart of the framework. It orchestrates the interaction between the agent, the model provider, and the tools.
3.  **Model Providers (`providers/`)**:
    - `base.py`: Defines the common interface for all providers.
    - `openai_compatible.py`: Implements an OpenAI-compatible HTTP provider.
    - `ollama.py`: Implements an Ollama-compatible provider.
4.  **Tool Registry (`tools/`)**: A central registry where developers can register Python functions as tools that the agent can call.
5.  **Logging (`logging/`)**: Records execution history, including start time, duration, and success/failure status.
6.  **CLI (`cli.py`)**: A Typer-based command-line interface for interacting with the framework.

### Workflow

1.  The user provides a configuration file and a task via the CLI.
2.  The `Engine` loads the configuration and initializes the appropriate `Provider`.
3.  The `Engine` prepares the conversation context and available `Tools`.
4.  The `Engine` sends the request to the `Provider`.
5.  If the model requests a tool call, the `Engine` executes the tool from the `Registry` and sends the result back to the model.
6.  The final response is returned to the user, and the execution is logged.

## Roadmap

- [x] Core MVP (Configuration, Providers, Engine, Tools, CLI, Logging)
- [ ] Persistent agent memory
- [ ] Multi-agent collaboration
- [ ] Additional model providers
- [ ] Plugin ecosystem
- [ ] Web dashboard
- [ ] Scheduling
- [ ] Observability
- [ ] Agent workflows
