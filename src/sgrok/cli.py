from pathlib import Path

import typer

from .data_manager import DataManager
from .config_manager import ConfigManager
from .grok_handler import (
    Groks,
    sGrok,
    load_and_calculate_single_usage,
    calculate_local_usage,
    calculate_global_usage,
)
from .utils import print

# main app
app = typer.Typer()
# sub command apps
app_new = typer.Typer()
# app_run = typer.Typer()
app_show = typer.Typer()
app_test = typer.Typer()
# sub command linking
# app.add_typer(app_run, name="run", help="load model, check prompt, fire")
app.add_typer(app_new, name="new", help="create new base, role or chat")
app.add_typer(app_show, name="show", help="display useful information")
app.add_typer(app_test, name="test", help="debug newest functions")


def main() -> None:
    print("Hello from s'grok!")
    app()


@app.command()
def init(name: str = "base"):
    """create new sgrok base"""
    DataManager().create_new_base(name)


@app.command()
def fire(model: Groks = Groks.G4FR):
    """Send and receive TEXT? prompt and response"""
    grok = sGrok(model=model)
    grok.fire()


@app_new.command()
def tree():
    """extend tree"""
    DataManager().extend_tree()


@app.command()
def loop():
    """launch pipeline (Coming Soon)"""
    # HACK: pipeline for multiple prompts
    # - reuse previous responses
    # - ultimate reasoning
    # (make sgrok usable as library for the pdf process project)


# @app_run.command()
@app.command()
# WARN: combine with fire, check default None
def image(input_image_paths: list[Path] | None = None, model: Groks = Groks.G4FR):
    """Send and 'receive' images"""
    # TODO: image processing
    # - img2img
    # - txt2img
    # - which groks? select somehow
    print("send image with prompt")
    print(input_image_paths)
    grok = sGrok(model=model)
    grok.send_image(input_image_paths)


@app_new.command("tree")
def new_tree(tree_name="tree"):
    """create new tree or extend"""
    DataManager().create_new_tree(tree_name)


@app_new.command()
def role(conversation_name):
    """create new role, stored {global|local}"""
    # TODO: create "new role" function


@app.command("usage")
# TODO: improve argument naming in CLI
def usage_from_path(path: Path = Path.cwd(), all: bool = False):
    """calculate usage of local folder or single file"""
    if all:
        return calculate_global_usage()
    if path.is_dir():
        calculate_local_usage(path)
    elif path.is_file():
        load_and_calculate_single_usage(path)
    else:
        print(f"something wrong with: {path}")


@app_show.command("bases")
def all_bases():
    """show path and status of all bases"""
    DataManager().show_all_bases()


@app_test.command("image")
def test_image():
    """encode/decode base64 string image"""
    image_path = "/home/silvan/PolyBox/Pictures/square/kolloseo.jpg"
    # encode
    image_string = DataManager.encode_image(Path(image_path))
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
        "completionTokens": 2991,
        "promptTokens": 2025,
        "totalTokens": 5647,
        "promptTextTokens": 2025,
        "reasoningTokens": 631,
        "cachedPromptTextTokens": 679,
    }
    print(model.calculate_single_usage(token_usage))


@app_test.command("pick")
def folder_pick():
    """pick from folder"""
    DataManager.pick_from_folder(Path.cwd())


@app_test.command("role")
def pick_role():
    DataManager().pick_role()


@app_test.command()
def config(model: Groks = Groks.G41FR):
    """just the current ongoing test"""
    config = ConfigManager()
    print(vars(config))
    print(config.config)


@app_test.command()
def dm(model: Groks = Groks.G41FR):
    """test DataManager"""
    print(DataManager.timestamp)


@app_test.command()
def test(model: Groks = Groks.G41FR):
    """just the current ongoing test"""
    print(DataManager().extend_tree("tepppt", "test"))
