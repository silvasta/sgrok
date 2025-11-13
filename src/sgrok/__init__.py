import typer
from rich.console import Console

from pathlib import Path
from .grok_handler import Groks, sGrok
from .data_manager import DataManager, sRole, ConfigManager
from .usage import total_token, calculate_single

console = Console()
print = console.print
# TODO: move rich to proper place (AND typer?)

app = typer.Typer()

# HACK: use texualize!
# HACK: use ID!!!


@app.command()
def image(input_image_path: Path, model: Groks = Groks.G2_I, role: sRole = sRole.IMG):
    # TODO: handle img2img OR txt2img (or img2txt?), adapt/remove role
    """
    Create images. Not implemented so far, image as input!
    """
    typer.echo("Loading model for image creation...")
    grok = sGrok(model=model, role=role)
    # image_path = Path("/home/silvan/PolyBox/Pictures/square/kolloseo.jpg")
    input_image = input_image_path
    grok.add_image_to_prompt(input_image)
    print("last check before deployment", style="red")
    command: str = input("type 'ok' to launch: ")
    if command == "ok":
        # grok.create_image()
        grok.rotate_prompt()
        grok.fire()
        print(grok.response)
        grok.process_response()
        DataManager.decode_image(grok.response.image)  # ty:ignore
    else:
        print("see you when prompt and command chain is ready!", style="cyan")


@app.command()
def usage():
    """
    Not implemented! calculate and show usage
    """
    # TODO: picker?
    typer.echo("Calculating usage...")
    # total_token()
    usage_name: str = "251026-law_G4_FR_2025-10-26_18-58-55.txt"

    calculate_single(usage_name)


@app.command()
def create(conversation_name):
    """
    create new conversation
    """
    # TODO: role, ...
    DataManager.create_conversation(conversation_name)


@app.command()
def set():
    """
    set conversation
    """
    # TODO: role, ...
    conversation = DataManager.pick_conversation()
    DataManager.set_conversation(conversation)
    print("set conversation to:")
    print(DataManager.conversation, style="cyan")


@app.command()
def test_config():
    config = DataManager.config
    config["conversation"]["name"] = "251026-images"
    print(config)
    ConfigManager.write_config(config)


@app.command()
def test_path():
    model = Groks.G3
    role = sRole.SSE
    content_file_path: Path = DataManager.get_content_file_path(role.name)
    print(content_file_path)
    usage_file_path: Path = DataManager.get_usage_file_path(model.name)
    print(usage_file_path)


@app.command()
def test_image():
    """
    works
    """
    image_string = DataManager.encode_image(
        Path("/home/silvan/PolyBox/Pictures/square/kolloseo.jpg")
    )

    DataManager.decode_image(image_string)


@app.command()
def text(model: Groks = Groks.G4_FR, role: sRole = sRole.SSE):
    """
    Send and receive text prompt and response
    """
    typer.echo("Loading model...")
    grok = sGrok(model=model, role=role)
    print("last check before deployment", style="red")
    command: str = input("type 'ok' to launch: ")
    if command == "ok":
        grok.rotate_prompt()
        grok.fire()
        grok.process_response()
        calculate_single(DataManager.get_usage_name(model.name))
    else:
        print("see you when prompt and command chain is ready!", style="cyan")


def main() -> None:
    print("Hello from s'grok!")
    app()
