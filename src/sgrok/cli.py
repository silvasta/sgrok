from pathlib import Path

import typer

from .data_manager import DataManager
from .config_manager import ConfigManager
from .grok_handler import Groks, sGrok
from .utils import print

# main app
app = typer.Typer()
# sub command apps
app_test = typer.Typer()
app_new = typer.Typer()
app_run = typer.Typer()
app_usage = typer.Typer()
# sub command linking
app.add_typer(app_run, name="run", help="load model, check prompt, fire")
app.add_typer(app_new, name="new", help="create new base, role or chat")
app.add_typer(app_usage, name="usage", help="show token usage and cost")
app.add_typer(app_test, name="test", help="debug newest functions")


def main() -> None:
    print("Hello from s'grok!")
    app()


@app.command()
def loop():
    """launch pipeline (Coming Soon)"""
    # HACK: pipeline for multiple prompts
    # - reuse previous responses
    # - ultimate reasoning
    # (make sgrok usable as library for the pdf process project)


@app_run.command()
def text(model: Groks = Groks.G4FR):
    """Send and receive text prompt and response"""
    print(model.get_token_price())
    # grok = sGrok(model=model, role=role)
    # print("last check before deployment", style="red")
    # command: str = input("type 'ok' to launch: ")
    # if command == "ok":
    #     grok.rotate_prompt()
    #     grok.fire()
    #     grok.process_response()
    #     calculate_single(DataManager.get_usage_name(model.name))
    # else:
    #     print("see you when prompt and command chain is ready!", style="cyan")


@app_run.command()
def image(input_image_path: Path, model: Groks):
    """Send and receive images"""
    # TODO: image processing
    # - img2img
    # - txt2img
    # - img2txt
    # - adapt/remove role
    # - which groks? select somehow
    print("here will be image")
    ### ancient commands, maybe something useful?
    # grok.add_image_to_prompt(input_image_path)
    # grok.create_image()
    # DataManager.decode_image(grok.response.image)  # ty:ignore


@app_new.command()
def base(name):
    """create new sgrok base"""
    # TODO: save path to directory at: ~/.local/state/sgrok/
    DataManager.create_new_base(name)


@app_new.command()
def chat(conversation_name):
    """create new conversation"""
    # TODO: create "new conversation" function
    # - use ID, somehow save intermediate state


@app_new.command()
def role(conversation_name):
    """create new role, stored {global|local}"""
    # TODO: create "new role" function
    # - folder for {global|local} roles


@app_usage.command()
def single():
    """calculate and show usage of single conversation"""
    # TODO: single usage


@app_usage.command()
def local():
    """calculate and show total usage of local base"""
    # TODO: total local usage


@app_usage.command()
def total():
    """calculate and show total usage of all bases"""
    # TODO: total global usage


# REMOVE: "teleport to conversation"?
# replace set with something
# @app.command()
# def set():
#     """set conversation"""
#     conversation = DataManager.pick_conversation()
#     DataManager.set_conversation(conversation)
#     print("set conversation to:")
#     print(DataManager.conversation, style="cyan")


@app_test.command("image")
def test_image():
    """
    encode / decode base64 works
    """
    # encode
    image_string = DataManager.encode_image(
        Path("/home/silvan/PolyBox/Pictures/square/kolloseo.jpg")
    )
    # decode
    DataManager.decode_image(image_string)


@app_test.command("grok")
def test_grok(model: Groks = Groks.G41FR):
    """testing differentr grok modifications"""
    print(f"{model=}")
    print(f"{model.value=}")
    print(f"{model.name=}")
    print(f"{model.get_api_name()=}")
    token_usage = {
        "completion_tokens": 2060,
        "prompt_tokens": 946,
        "total_tokens": 3439,
        "prompt_text_tokens": 946,
        "reasoning_tokens": 433,
        "cached_prompt_text_tokens": 676,
    }
    print(model.calculate_single_usage(token_usage))


@app_test.command()
def folder():
    """pick from folder"""
    DataManager.pick_from_folder(Path.cwd())


@app_test.command()
def test(model: Groks = Groks.G41FR):
    """just the current ongoing test"""
    # config = ConfigManager()
    sgrok = sGrok(model)
