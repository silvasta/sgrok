from pathlib import Path

import typer

from .data_manager import DataManager
from .config_manager import ConfigManager
from .grok_handler import Groks, sGrok
from .usage import calculate_single, total_token
from .utils import print

app = typer.Typer()

# HACK: use ID!!!


@app.command()
def loop():
    """
    Launch pipeline
    """
    # HACK: pipeline for multiple prompts
    # - reuse previous responses
    # - ultimate reasoning
    # (make sgrok usable as library for the pdf process project)


@app.command()
def create(conversation_name):
    """
    Create new project, conversation, role
    """
    # WARN: proper name, project / topic?
    # save link to directory at:
    # - ~/.local/state/sgrok/
    # TODO:
    # - project
    # - ~/.local/state/sgrok/
    # - conversation (ID?)
    # - role
    DataManager.create_conversation(conversation_name)


@app.command()
def usage():
    """
    Calculate and show project or total usage
    """
    # TODO: usage
    # - single response
    # - single project
    # - total
    typer.echo("Calculating usage...")
    # total_token()
    usage_name: str = "251026-law_G4_FR_2025-10-26_18-58-55.txt"
    calculate_single(usage_name)


# @app.command()
# def text(model: Groks = Groks.G4_FR, role: sRole = sRole.SSE):
#     """
#     Send and receive text prompt and response
#     """
#     typer.echo("Loading model...")
#     grok = sGrok(model=model, role=role)
#     print("last check before deployment", style="red")
#     command: str = input("type 'ok' to launch: ")
#     if command == "ok":
#         grok.rotate_prompt()
#         grok.fire()
#         grok.process_response()
#         calculate_single(DataManager.get_usage_name(model.name))
#     else:
#         print("see you when prompt and command chain is ready!", style="cyan")


# @app.command()
# def image(input_image_path: Path, model: Groks = Groks.G2_I, role: sRole = sRole.IMG):
#     """
#     Image Input/Output
#     """
#     # TODO: image processing
#     # - img2img
#     # - txt2img
#     # - img2txt
#     # - adapt/remove role
#     # - which groks? select something
#     typer.echo("Loading model for image creation...")
#     grok = sGrok(model=model, role=role)
#     # image_path = Path("/home/silvan/PolyBox/Pictures/square/kolloseo.jpg")
#     input_image = input_image_path
#     grok.add_image_to_prompt(input_image)
#     # MOVE: common parts to grok_handler
#     print("last check before deployment", style="red")
#     command: str = input("type 'ok' to launch: ")
#     if command == "ok":
#         # grok.create_image()
#         grok.rotate_prompt()
#         grok.fire()
#         print(grok.response)
#         grok.process_response()
#         DataManager.decode_image(grok.response.image)  # ty:ignore
#     else:
#         print("see you when prompt and command chain is ready!", style="cyan")


# @app.command()
# def set():
#     """
#     set conversation
#     """
#     # REMOVE: no longer needed
#     # replace with something like
#     # "teleport to conversation"?
#     conversation = DataManager.pick_conversation()
#     DataManager.set_conversation(conversation)
#     print("set conversation to:")
#     print(DataManager.conversation, style="cyan")


@app.command()
def test_image():
    """
    works (with local data)
    """
    # TODO: test with response and finally save

    # encode
    image_string = DataManager.encode_image(
        Path("/home/silvan/PolyBox/Pictures/square/kolloseo.jpg")
    )
    # decode
    DataManager.decode_image(image_string)


@app.command("tg")
def test_grok(model: Groks = Groks.G41FR):
    """testing differentr grok modifications"""
    # print(model)
    # print(model.value)
    # print(model.name)
    # print(model.get_api_name())
    token_usage = {
        "completion_tokens": 2060,
        "prompt_tokens": 946,
        "total_tokens": 3439,
        "prompt_text_tokens": 946,
        "reasoning_tokens": 433,
        "cached_prompt_text_tokens": 676,
    }
    print(model.calculate_usage(token_usage))


@app.command("t")
def test():
    DataManager.pick_from_folder(Path.cwd())
