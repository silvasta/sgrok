import json
import os
from datetime import datetime
from enum import Enum
from pathlib import Path

from dotenv import load_dotenv
from rich.console import Console
from xai_sdk import Client
from xai_sdk.chat import Response, image, system, user
from xai_sdk.sync.chat import Chat

from .data_manager import DataManager, sRole

console = Console()
print = console.print


class Groks(str, Enum):
    G1_CF = "grok-code-fast-1"
    G2_I = "grok-2-image-1212"
    G3 = "grok-3"
    G3_M = "grok-3-mini"
    G4 = "grok-4"
    G4_FNR = "grok-4-fast-non-reasoning"
    G4_FR = "grok-4-fast-reasoning"

    # trick because of typer, cli arguments terrible
    def __init__(self, val):
        self.val = val

    # redefine the value return
    def api_name(self):
        return self.val

    # trick because of typer, cli arguments terrible
    @property
    def value(self):
        return self.name


class sGrok:
    client: Client
    chat: Chat
    response: Response
    model: Groks
    role: sRole

    def __init__(self, model: Groks, role: sRole, timeout: int = 3600):
        self.load_client(timeout)
        self.model = model
        self.role = role
        self.load_chat()
        self.attach_role(role)
        self.load_prompt()

    def load_client(self, timeout):
        load_dotenv()
        self.client = Client(
            api_key=os.getenv(key="XAI_API_KEY"),
            timeout=timeout,
        )

    def load_chat(self):
        api_model: str = self.model.api_name()
        # HACK: use ID!!!
        self.chat = self.client.chat.create(model=api_model)
        print(api_model, style="cyan")
        print("...succesfully created chat!", style="green")

    def attach_role(self, role):
        # TODO: role picker
        role_description = DataManager.read_system_role(role)
        print("role:", style="blue")
        print(role.file_name())
        self.chat.append(system(role_description))

    # def load_conversation(self):
    #     # TODO: select conversation during run
    #     self.conversation = Paths.conversation
    #     # for p in Paths.conversation_path.iterdir():
    #     #     print(p.stem)

    def load_prompt(self):
        prompt: str = DataManager.read_prompt()
        print("prompt:", style="blue")
        print(prompt)
        self.chat.append(user(prompt))

    def add_image_to_prompt(self, image_path: Path):
        base64_image = DataManager.encode_image(image_path)
        self.chat.append(
            user(image(image_url=f"data:image/jpeg;base64,{base64_image}"))
        )

    def fire(self):
        print("send API request now!", style="green")
        self.response = self.chat.sample()

        #  HACK: response.id
        # chat = client.chat.create(model="grok-4", store_messages=True)
        # chat = client.chat.create( model="grok-4", previous_response_id=response.id, store_messages=True,)
        print(self.response.content)
        print(self.response.usage)

    def create_image(self):
        self.response = self.client.image.sample(  # ty:ignore
            image_format="base64",
            model=Groks.G2_I.api_name(),
            prompt=DataManager.read_prompt(),
        )
        # FIX: image creation
        # DataManager.decode_image(response.image)

    def process_response(self):
        print("results written to:", style="cyan")
        # MOVE: I/O to datamanger?

        # content
        content_file_path: Path = DataManager.get_content_file_path(self.role.name)
        with open(content_file_path, "a") as f:
            f.write(self.response.content)
        print(content_file_path)
        # usage
        usage_file_path: Path = DataManager.get_usage_file_path(self.model.name)
        with open(usage_file_path, "a") as f:
            f.write(str(self.response.usage))
        print(usage_file_path)

        full_respones_path = DataManager.full_respones_path
        with open(full_respones_path, "a") as f:
            # WARN: needs some conversion
            f.write(str(self.response))
        print(full_respones_path)

    def rotate_prompt(self):
        prompt = DataManager.promp_file_name
        move_path = DataManager.rotated_prompt
        prompt.rename(move_path)
        prompt.touch()

    # REMOVE: after fixed image
    # def create_image(self):
    #     response = self.client.image.sample(
    #         image_format="base64",
    #         model=Groks.G2_I.api_name(),
    #         prompt=DataManager.read_prompt(),
    #     )
    #     output_path: Path = self.conversation / f"{self.timestamp}_response.png"
    #     DataManager.decode_image(response.image, output_path)
