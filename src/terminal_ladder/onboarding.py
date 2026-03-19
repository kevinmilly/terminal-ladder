import typer
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm

from .state import StateStore, UserProfile
from .env import get_platform_info

console = Console()

def run_onboarding(store: StateStore):
    console.print(Panel(
        "[bold green]Welcome to Terminal Ladder![/bold green]\n\n"
        "This tool will take you from shell basics to confident system investigation.\n"
        "Let's get you set up.",
        title="Onboarding"
    ))

    name = Prompt.ask("What's your name?")
    skill_level = Prompt.ask(
        "What's your current CLI skill level?",
        choices=["beginner", "intermediate", "advanced"],
        default="beginner"
    )

    info = get_platform_info()
    shell_val = getattr(info["shell"], "value", str(info["shell"]))
    
    profile = UserProfile(
        name=name,
        skill_level=skill_level,
        preferred_shell=shell_val,
        completed_missions=[]
    )
    
    store.save_profile(profile)
    
    console.print(f"\n[green]Great to meet you, {name}![/green]")
    console.print(f"We've detected you are using [bold blue]{shell_val}[/bold blue].")
    
    ready = Confirm.ask("\nReady to start your first mission?")
    if ready:
        return True
    return False
