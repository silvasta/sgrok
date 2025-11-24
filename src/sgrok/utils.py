from rich.console import Console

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
