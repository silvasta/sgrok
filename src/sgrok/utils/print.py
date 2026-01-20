from rich.console import Console
from rich.markdown import Markdown


class Printer:
    def __init__(self, colors: dict[str, str]):
        self._colors: dict[str, str] = colors
        self.console = Console()

    def title(self, text: str, color="cyan") -> None:
        """print H1 cyan"""
        self.console.print(
            Markdown(
                f"# {text}",
            ),
            justify="center",
            style=f"bold white on {color}",
        )

    def success(self, text: str) -> None:
        """print H2 green"""
        self.console.print(
            Markdown(
                f"## {text}",
            ),
            justify="center",
            style="bold white on green",
        )

    def fail(self, text: str) -> None:
        """print H2 red"""
        self.console.print(
            Markdown(
                f"## {text}",
            ),
            justify="center",
            style="bold white on red",
        )

        # TODO: nice tree print

    def md_text(self, md_text: str) -> None:
        self.console.print(
            Markdown(
                f"{md_text}",
            ),
            justify="left",
            style="cyan",
        )


# PARAM: print colors
colors: dict[str, str] = {
    "black": "black on white",
    "blue": "blue",
    "cyan": "cyan",
    "green": "green",
    "magenta": "magenta",
    "white": "white",
    "yellow": "yellow",
}


def color_factory(field_name):
    def prop(self, text: str) -> None:
        color: str = self._colors.get(field_name)
        self.console.print(text, style=color)

    return prop


for color in colors.keys():
    # Use setattr to attach the property to the CLASS, not the instance
    setattr(Printer, color, color_factory(color))


# def try_colors():
#     # REMOVE:
#     p = Printer(colors)
#     p.success("color test")
#     p.blue("blue")
#     p.black("black on white")
#     p.white("white")
#     p.fail("color test")
# try_colors()

printer = Printer(colors)
