import json
import os
from pathlib import Path

from ..utils.print import printer
from google.protobuf import json_format
from loguru import logger
from xai_sdk import Client
from xai_sdk.chat import Response, image, system, user
from xai_sdk.sync.chat import Chat

from .data import DataManager
from .models import Groks
from .base_model import Model


class Grok(Model):
    model: Groks
    client: Client
    chat: Chat
    role: str
    response: Response
    previous_response_id: str | None = None

    def __init__(self, model: Groks, timeout: int = 3600, role=None):
        self.model: Groks = model
        self.load_client(timeout)
        self.load_chat()
        # TODO: self.attach_role(role)

    def load_client(self, timeout):
        # MOVE: load_client to Model
        self.client = Client(api_key=os.getenv(key="XAI_API_KEY"), timeout=timeout)
        logger.debug(f"client loaded with api key, timeout set to: {timeout}")

    def load_chat(
        self,
    ):
        self.chat: Chat = self.client.chat.create(
            model=self.model.api_name,
            store_messages=True,
            previous_response_id=self.previous_response_id,
        )

    def attach_role(self, role):
        role: str = self.data.load_system_role(role)
        self.chat.append(system(role))

    def load_prompt(self):
        # MOVE:
        prompt: str = self.data.load_prompt()
        self.chat.append(user(prompt))

    def add_image_to_prompt(self, image_path: Path):
        # MOVE:
        base64_image = DataManager.encode_image(image_path)
        self.chat.append(
            user(image(image_url=f"data:image/jpeg;base64,{base64_image}"))
        )

    def last_check(self):
        """show prompt, ok or reload until fine or exit"""
        # MOVE: last check definetly in Model
        ready = False
        while not ready:
            self.load_prompt()
            print(f"model is: {self.model}")
            # TODO: show model, role, all on bottom of text
            printer.title("Last check before deployment")
            command: str = input("type 'ok' to launch, 'r' to reload: ")
            if command == "ok":
                ready = True
            elif command == "r":
                continue
            else:
                printer.print(
                    "see you when prompt and command chain is ready!", style="yellow"
                )
                return

    def fire(self, fire=False):
        # NEXT: fire definetly in Model
        """prepare and execute prompt"""
        if not fire:
            self.last_check()
        self.data.rotate_prompt()  # WARN: consider multiple models using the prompt
        # TODO: progressbar useless but something like a CLI time counter?
        printer.print("send API request now!", style="green")
        self.response: Response = self.chat.sample()
        self.process_response()

    def send_image(self, image_paths: list[Path], ready=False):  # HACK:
        """prepare and execute prompt with image sending"""
        for image_path in image_paths:
            # MOVE: to data
            if not image_path.is_file():
                logger.error(f"Invalid image path argument! {image_path}")
                # TODO: raise error?
                return
            self.add_image_to_prompt(image_path)
            printer.print("Image added to chat:", style="blue")
            printer.print(image_path, style="green")
        print()
        # OPTIMIZE: same as fire(), somehow combine and refractor only neccessary
        if not ready:
            self.last_check()
        self.data.rotate_prompt()
        printer.print("send API request now!", style="green")
        self.response = self.chat.sample()
        self.process_response()
        logger.debug("succesfully sent images!")

    def process_response(self):
        content = self.response.content
        printer.success("Response Content")
        printer.print(content)
        # transform protocol buffer to dict
        usage: str = json_format.MessageToJson(self.response.usage)
        try:
            # TEST: so far just empty dict... {}
            # Assuming self.response has serializable attributes
            full_dict = {
                k: v
                for k, v in vars(self.response).items()
                # TEST: if not k.startswith("_")
            }
            print(full_dict)
            full_response = json.dumps(
                full_dict, default=str, indent=2
            )  # 'default=str' handles non-JSON types
            print(full_response)
            with open("full-response_dict.json", "w") as f:
                f.write(full_response)
        except Exception as e:
            logger.error(f"Failed to serialize response as dict: {e}")
        # REMOVE: old full_response (after new works!)
        full_response: str = str(self.response)
        with open("full-response_str.json", "w") as f:
            f.write(full_response)
        # save results
        print("results written to:", style="cyan")
        # NEXT:
        for path, data in zip(
            [
                self.DM.get_content_file_path(absolute=False),
                self.DM.get_local_usage_file_path(self.model),
                self.DM.get_global_usage_file_path(self.model),
                self.DM.get_full_response_file_path(),
            ],
            [
                content,
                usage,
                usage,
                full_response,
            ],
        ):
            # NOTE: use polar to process and store? maybe parquet
            with open(path, "w") as f:
                f.write(data)
