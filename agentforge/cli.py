import typer
from rich.console import Console
from rich.table import Table
from pathlib import Path
import asyncio
import sys

from agentforge.engine import AgentEngine
from agentforge.config import load_config
from agentforge.logging.execution import Logger

app = typer.Typer(help="AgentForge CLI")
console = Console()

@app.command()
def version():
    """Show the version of AgentForge."""
    console.print("[bold blue]AgentForge[/bold blue] v0.1.0")

@app.command()
def init():
    """Initialize a new agent project."""
    config_content = """name: my_agent
description: A simple agent
system_instructions: You are a helpful assistant.
provider:
  type: openai
  base_url: https://api.openai.com/v1
  model_name: gpt-3.5-turbo
  api_key_env: OPENAI_API_KEY
temperature: 0.7
max_tokens: 1024
tools: []
"""
    config_path = Path("agent.yaml")
    if config_path.exists():
        console.print(f"[red]Error: {config_path} already exists.[/red]")
        raise typer.Exit(1)

    config_path.write_text(config_content)
    console.print(f"[green]Initialized new agent project with {config_path}[/green]")

@app.command()
def validate(config_path: str = "agent.yaml"):
    """Validate an agent configuration file."""
    try:
        load_config(config_path)
        console.print("[green]Configuration is valid![/green]")
    except Exception as e:
        console.print(f"[red]Configuration error: {e}[/red]")
        raise typer.Exit(1)

@app.command()
def run(
    config_path: str = "agent.yaml",
    task: str = typer.Argument(..., help="The task to perform")
):
    """Run an agent with a specific task."""
    engine = AgentEngine(config_path)

    async def _run():
        with console.status("[bold green]Agent is thinking...[/bold green]"):
            try:
                result = await engine.run(task)
                console.print("\n[bold]Agent Response:[/bold]")
                console.print(result)
            except Exception as e:
                console.print(f"\n[bold red]Execution failed:[/bold red] {e}")
                raise typer.Exit(1)

    asyncio.run(_run())

@app.command()
def logs():
    """Show execution logs."""
    logger = Logger()
    history = logger.get_history()

    if not history:
        console.print("[yellow]No execution logs found.[/yellow]")
        return

    table = Table(title="Execution History")
    table.add_column("Time", style="cyan")
    table.add_column("Agent", style="magenta")
    table.add_column("Task", style="green")
    table.add_column("Status", style="bold")
    table.add_column("Duration (s)", justify="right")

    for entry in history:
        status = "[green]Success[/green]" if entry['success'] else "[red]Failed[/red]"
        table.add_row(
            entry['start_time'][:19],
            entry['agent_name'],
            entry['task'][:30] + ("..." if len(entry['task']) > 30 else ""),
            status,
            f"{entry['duration']:.2f}"
        )

    console.print(table)

@app.command()
def doctor():
    """Check the environment and dependencies."""
    console.print("[bold blue]AgentForge Doctor[/bold blue]")

    # Check Python version
    import sys
    console.print(f"- Python version: {sys.version.split()[0]}")

    # Check for required env vars (example)
    import os
    if "OPENAI_API_KEY" in os.environ:
        console.print("- OPENAI_API_KEY: [green]Set[/green]")
    else:
        console.print("- OPENAI_API_KEY: [yellow]Not set[/yellow]")

    console.print("\n[bold green]Environment check complete.[/bold green]")

if __name__ == "__main__":
    app()
