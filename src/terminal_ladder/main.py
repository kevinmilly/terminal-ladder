import os
import shutil
import tempfile
import subprocess
import time
from pathlib import Path
from typing import Optional, Annotated

import typer
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.prompt import Confirm

from .env import get_platform_info, Platform, Shell
from .mission import Mission
from .state import StateStore
from .onboarding import run_onboarding

app = typer.Typer(help="Terminal Ladder: Terminal-first training.")
console = Console()
store = StateStore()

def get_mission_path(mission_id: str) -> Path:
    return Path(__file__).parent / "missions" / f"{mission_id}.yaml"

def get_next_mission_id() -> Optional[str]:
    """Find the first incomplete mission ID."""
    mission_dir = Path(__file__).parent / "missions"
    profile = store.get_profile()
    completed = profile.completed_missions if profile else []
    
    for m_file in sorted(mission_dir.glob("*.yaml")):
        m_id = m_file.stem
        if m_id not in completed:
            return m_id
    return None

@app.callback(invoke_without_command=True)
def main(ctx: typer.Context):
    """Initial check for onboarding."""
    if ctx.invoked_subcommand is None:
        profile = store.get_profile()
        if not profile:
            if run_onboarding(store):
                # Trigger the first mission
                ctx.invoke(run_command, mission_id="navigation-101")
        else:
            console.print(Panel(
                f"[bold green]Welcome back, {profile.name}![/bold green]\n"
                f"Completed: [bold blue]{store.get_completed_count()}[/bold blue] missions.",
                title="Terminal Ladder"
            ))
            
            next_id = get_next_mission_id()
            if next_id:
                if Confirm.ask(f"Ready to tackle the next mission: [bold cyan]{next_id}[/bold cyan]?", default=True):
                    ctx.invoke(run_command, mission_id=next_id)
                else:
                    ctx.invoke(list_missions)
            else:
                console.print("[bold green]You've completed all available missions! Bravo![/bold green]")
                ctx.invoke(list_missions)

@app.command("info")
def info_command():
    """Show platform and shell information."""
    info = get_platform_info()
    console.print(Panel(
        f"[bold blue]Platform:[/bold blue] {info['platform']}\n"
        f"[bold blue]Shell:[/bold blue] {info['shell']}\n"
        f"[bold blue]OS Version:[/bold blue] {info['os_version']}",
        title="Environment Detection"
    ))

@app.command("run")
def run_command(mission_id: Annotated[str, typer.Argument()] = "navigation-101"):
    """Run a mission with optional hints and scoring."""
    mission_path = get_mission_path(mission_id)
    if not mission_path.exists():
        console.print(f"[bold red]Error:[/bold red] Mission {mission_id} not found.")
        raise typer.Exit(1)

    with open(mission_path, "r") as f:
        mission = Mission.from_yaml(f.read())

    info = get_platform_info()
    payload = mission.get_payload(info["platform"], info["shell"])

    if not payload:
        console.print(f"[bold red]Error:[/bold red] No payload found for {info['platform']}/{info['shell']}")
        raise typer.Exit(1)

    console.print(Panel(Markdown(mission.scenario), title=f"Mission: {mission.title}"))
    console.print(f"\n[bold green]Task:[/bold green] {payload.task}")

    hint_used = False
    
    # Set up temp lab
    with tempfile.TemporaryDirectory(prefix="tl_lab_") as temp_dir:
        temp_path = Path(temp_dir)
        
        # Initial Setup
        if payload.setup:
            if info["platform"] == Platform.WINDOWS:
                subprocess.run(["powershell.exe", "-Command", payload.setup], cwd=temp_path, check=True, capture_output=True)
            else:
                subprocess.run(payload.setup, shell=True, cwd=temp_path, check=True, capture_output=True)

        while True:
            console.print("\n[bold yellow]Entering Lab...[/bold yellow]")
            console.print("[dim]Type 'exit' to submit for validation or get a hint if you're stuck.[/dim]\n")

            start_time = time.time()
            if info["platform"] == Platform.WINDOWS:
                subprocess.run(["powershell.exe", "-NoLogo"], cwd=temp_path)
            else:
                shell_cmd = os.environ.get("SHELL", "/bin/bash")
                subprocess.run([shell_cmd], cwd=temp_path)
            
            elapsed = time.time() - start_time
            console.print("\n[bold blue]Validating...[/bold blue]")
            
            # Validation
            success = False
            if info["platform"] == Platform.WINDOWS:
                res = subprocess.run(["powershell.exe", "-Command", payload.validation], cwd=temp_path, capture_output=True, text=True)
                success = res.returncode == 0 and ("True" in res.stdout or res.stdout.strip() == "")
            else:
                res = subprocess.run(payload.validation, shell=True, cwd=temp_path)
                success = res.returncode == 0

            if success:
                score = 100
                if hint_used: score -= 20
                if elapsed > 300: score -= int((elapsed - 300) / 10)
                score = max(40, score)
                
                console.print(Panel(f"[bold green]SUCCESS![/bold green]\nMission: {mission.title}\nScore: {score}", border_style="green"))
                store.complete_mission(mission_id, score)
                break
            else:
                console.print("[bold red]FAILED![/bold red] The system state is not correct.")
                if payload.hint and not hint_used:
                    if Confirm.ask("Would you like a hint? [dim](-20 points)[/dim]"):
                        console.print(Panel(f"[bold cyan]Hint:[/bold cyan] {payload.hint}"))
                        hint_used = True
                
                if not Confirm.ask("Try again?"):
                    console.print("[yellow]Mission abandoned.[/yellow]")
                    break

@app.command("list")
def list_missions():
    """List available missions."""
    mission_dir = Path(__file__).parent / "missions"
    profile = store.get_profile()
    completed = profile.completed_missions if profile else []
    
    console.print("\n[bold]Available Missions:[/bold]")
    for m_file in sorted(mission_dir.glob("*.yaml")):
        m_id = m_file.stem
        with open(m_file, "r") as f:
            mission = Mission.from_yaml(f.read())
            status = "[green]✔[/green]" if m_id in completed else "[dim]○[/dim]"
            console.print(f"{status} {m_id: <20} - {mission.title}")

@app.command("status")
def status_command():
    """Show your progress and rank."""
    profile = store.get_profile()
    if not profile:
        console.print("[red]No profile found. Run 'terminal-ladder' to start onboarding.[/red]")
        return
    
    count = store.get_completed_count()
    console.print(Panel(
        f"[bold green]Operator Profile: {profile.name}[/bold green]\n"
        f"Skill Level: [cyan]{profile.skill_level}[/cyan]\n"
        f"Missions Completed: [bold blue]{count}[/bold blue]\n"
        f"Preferred Shell: {profile.preferred_shell}",
        title="Progression"
    ))

if __name__ == "__main__":
    app()

