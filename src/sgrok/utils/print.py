from rich.console import Console
from rich.markdown import Markdown


class Printer:
    def __init__(self):
        self.console = Console()

    def title(self, md_text: str) -> None:
        self.console.print(
            Markdown(
                f"# {md_text}",
            ),
            justify="center",
            style="bold white on cyan",
            # style="bold cyan on white",
        )

    def md_text(self, md_text: str) -> None:
        self.console.print(
            Markdown(
                f"{md_text}",
            ),
            justify="left",
            style="cyan",
            # style="bold cyan on white",
        )

    def cyan(self, text) -> None:
        self.console.print(text, style="cyan")

    def green(self, text) -> None:
        self.console.print(text, style="green")

    def magenta(self, text) -> None:
        self.console.print(text, style="magenta")


printer = Printer()
