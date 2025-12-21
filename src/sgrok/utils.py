from rich.console import Console
from pathlib import Path

# NOTE: printer
# - for log imporvement?
# - different colorschemes
# - other fancy rich stuff
console = Console()
print = console.print


def nothing(tokens):
    # HACK: use (similar to) this for print usage
    # - from original usage calculation
    for key, val in tokens.items():
        print(key, end=": ", style="yellow")
        print(val, style="bold cyan")


def find_project_root(indicator: Path) -> Path:
    """find root from nested path"""
    execution_dir = Path.cwd()
    # iterate upwards
    current_dir = execution_dir
    while current_dir != current_dir.parent:
        if (current_dir / indicator).exists():
            break
        current_dir = current_dir.parent
    if current_dir == Path("/"):
        # message if arrive at top root
        print("Project root not found!")
        print(f"return [cwd = {current_dir}] as project root")
        return execution_dir
    else:
        # project root according to indicator
        return current_dir
