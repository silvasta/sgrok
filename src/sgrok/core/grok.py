import json
import os
from pathlib import Path

from google.protobuf import json_format
from loguru import logger
from xai_sdk import Client
from xai_sdk.chat import Response, image, system, user
from xai_sdk.sync.chat import Chat

from .data import DataManager
from .grok_family import Groks


class sGrok:
    data: DataManager
    model: Groks
    client: Client
    chat: Chat
    role: str
    response: Response

    def __init__(self, model: Groks, timeout: int = 3600, role=None):
        self.model = model
        self.load_client(timeout)
        self.load_chat()
        self.attach_role(role)

    def load_client(self, timeout):
        self.client = Client(api_key=os.getenv(key="XAI_API_KEY"), timeout=timeout)
        logger.debug(f"client loaded with api key, timeout set to: {timeout}")

    def load_chat(self):
        api_model: str = self.model.get_api_name()
        #  HACK: response.id
        # chat = client.chat.create(model="grok-4", store_messages=True)
        # chat = client.chat.create( model="grok-4", previous_response_id=response.id, store_messages=True,)
        self.chat = self.client.chat.create(model=api_model)
        print(api_model, style="cyan")
        print("...succesfully created chat!", style="green")

    def attach_role(self, role):
        # HACK: dont attach when?
        role_description = self.DM.load_system_role(role)
        self.chat.append(system(role_description))

    def load_prompt(self):
        prompt: str = self.DM.load_prompt()
        self.chat.append(user(prompt))

    def add_image_to_prompt(self, image_path: Path):
        base64_image = DataManager.encode_image(image_path)
        self.chat.append(
            user(image(image_url=f"data:image/jpeg;base64,{base64_image}"))
        )

    def last_check(self):
        """show prompt, ok or reload until fine or exit"""
        ready = False
        while not ready:
            self.load_prompt()
            print(f"model is: {self.model}")
            print("last check before deployment", style="red")
            command: str = input("type 'ok' to launch, 'r' to reload: ")
            if command == "ok":
                ready = True
            elif command == "r":
                continue
            else:
                print("see you when prompt and command chain is ready!", style="cyan")
                return

    def fire(self, ready=False):
        """prepare and execute text prompt"""
        if not ready:
            self.last_check()
        self.DM.rotate_prompt()
        print("send API request now!", style="green")
        self.response = self.chat.sample()
        self.process_response()

    def send_image(self, image_paths: list[Path], ready=False):
        """prepare and execute prompt with image sending"""
        for image_path in image_paths:
            if not image_path.is_file():
                logger.error(f"Invalid image path argument! {image_path}")
                # TODO: raise error?
                return
            self.add_image_to_prompt(image_path)
            print("Image added to chat:", end=" ", style="blue")
            print(image_path, style="green")
        print()
        # OPTIMIZE: same as fire(), somehow combine and refractor only neccessary
        if not ready:
            self.last_check()
        self.DM.rotate_prompt()
        print("send API request now!", style="green")
        self.response = self.chat.sample()
        self.process_response()
        logger.debug("succesfully sent images!")

    def process_response(self):
        content = self.response.content
        print("   response content:   ", style="bold cyan on white")
        print(content)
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
            print(path, style="green")
        # calculate usage for display
        usage_dict: dict = json_format.MessageToDict(self.response.usage)
        self.model.calculate_single_usage(usage_dict)
