import typer
import json
from typing import Optional, List
from uuid import UUID
from promptlib.core.api import PromptLib
from tabulate import tabulate

app = typer.Typer(help="PromptLib Ultimate CLI - Professional Local Prompt Orchestration")
lib = None

def get_lib():
    global lib
    if lib is None:
        lib = PromptLib()
    return lib

@app.command()
def create(
    name: str = typer.Option(..., help="Name of the prompt"),
    content: str = typer.Option(..., help="Content of the prompt"),
    category: str = typer.Option("general", help="Category of the prompt"),
    tags: str = typer.Option("", help="Comma-separated tags")
):
    tag_list = [t.strip() for t in tags.split(",") if t.strip()]
    prompt = get_lib().create_prompt(name=name, content=content, category=category, tags=tag_list)
    typer.echo(f"Prompt created and indexed with ID: {prompt.id}")

@app.command()
def search(
    query: str, 
    k: int = typer.Option(5, help="Number of results"),
    semantic: bool = typer.Option(True, help="Enable semantic search")
):
    weight = 1.0 if semantic else 0.0
    results = get_lib().search(query, k=k, semantic_weight=weight)
    if not results:
        typer.echo("No prompts found.")
        return
    table = [[str(p.id)[:8], p.name, p.category, p.tags] for p in results]
    typer.echo(tabulate(table, headers=["ID", "Name", "Category", "Tags"], tablefmt="grid"))

@app.command()
def optimize(prompt_id: UUID):
    result = get_lib().optimize_prompt(prompt_id)
    typer.echo("--- Optimization Suggestions ---")
    for suggestion in result["suggestions"]:
        typer.echo(f"- {suggestion}")
    typer.echo("\n--- Optimized Content Preview ---")
    typer.echo(result["optimized"])

@app.command()
def execute(
    prompt_id: UUID,
    vars_json: Optional[str] = typer.Option(None, "--vars", help="JSON string of variables")
):
    variables = json.loads(vars_json) if vars_json else {}
    try:
        result = get_lib().render(prompt_id, variables)
        typer.echo("--- Execution Output ---")
        typer.echo(result)
    except Exception as e:
        typer.echo(f"Error: {e}", err=True)

@app.command()
def agents():
    agents = get_lib().agent_orchestrator.list_agents()
    table = [[str(a.id)[:8], a.name, a.role, a.capabilities] for a in agents]
    typer.echo(tabulate(table, headers=["ID", "Name", "Role", "Capabilities"], tablefmt="grid"))

@app.command()
def agent_run(
    agent_id: UUID,
    task: str,
    data_json: Optional[str] = typer.Option(None, "--data", help="JSON string of task data")
):
    data = json.loads(data_json) if data_json else {}
    result = get_lib().run_agent(agent_id, task, data)
    typer.echo(json.dumps(result, indent=2))

@app.command()
def reindex():
    get_lib().reindex()
    typer.echo("System reindexed successfully.")

if __name__ == "__main__":
    app()
