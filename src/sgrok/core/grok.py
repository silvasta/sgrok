import json
import os
from pathlib import Path
from typing import Any, Literal

from google.protobuf import json_format
from loguru import logger
from xai_sdk import Client
from xai_sdk.chat import Response, image, system, user
from xai_sdk.sync.chat import Chat

from ..utils.print import printer
from .base_model import Model
from .data import DataManager
from .models import Groks


class Grok(Model):
    # - - - __init__ - - - #
    model: Groks
    previous_response_id: str | None = None
    # - - - load_client - - - #
    timeout: int = 3600
    client: Client
    # - - -  load_chat - - - #
    chat: Chat
    # - - - Fire - - - #
    response: Response

    def __init__(
        self,
        data: DataManager,
        model: Groks,
        reasoning_effort: Literal["high", "low"] | None = None,
        store_messages: bool = False,  # WARNING: set store_messages to True
    ):
        self.data: DataManager = data
        self.model: Groks = model
        self.load_client()
        # chat
        self.previous_response_id: str = self.data.get_previous_id(model)
        self.prepare_chat(store_messages, reasoning_effort)

    def load_client(self):
        self.client = Client(api_key=os.getenv(key="XAI_API_KEY"), timeout=self.timeout)
        logger.debug("Client loaded")

    def prepare_chat(
        self, store_messages: bool, reasoning_effort: Literal["high", "low"] | None
    ):
        param: dict = {
            "model": self.model.api_name,
            "store_messages": store_messages,
        }
        if self.previous_response_id:
            param |= {
                "previous_response_id": self.previous_response_id,
            }
        if reasoning_effort:
            if not self.model.can_reasoning:
                logger.warning(f"Attempt to asign {reasoning_effort=} to {self.model=}")
            else:
                param |= {"reasoning_effort": reasoning_effort}

        self.chat: Chat = self.client.chat.create(**param)

    def fire(self, fire=False):
        """Assemble prompt and release"""
        self.attach_role()
        self.attach_prompt()
        self.attach_image()
        # - files
        # Fire
        self.response: Response = self.chat.sample()
        # finish
        self.process_response()

    def attach_role(self):
        role: str = self.data.system_role
        self.chat.append(system(role))

    def attach_prompt(self):
        prompt: str = self.data.prompt
        self.chat.append(user(prompt))

    def attach_image(self):
        for i in self.data.input_images:
            # TEST: load images to grok, jpeg?
            self.chat.append(
                user(image(image_url=f"data:image/jpeg;base64,{i}")),
            )

    def process_response(self):
        try:
            content: str = self.response.content
            printer.success("Response Content")
            printer.print(content)
            # transform protocol buffer to dict
            usage: str = json_format.MessageToJson(self.response.usage)
            printer.print(usage)
            full_response: str = str(self.response)
        except Exception as e:
            logger.error(f"Error for {self.model.api_name}")
            logger.error(e)
        # NEXT: grok response to data

    def demo_files():
        # TASK: Grok file handling
        client = Client(api_key=os.getenv("XAI_API_KEY"))
        # Upload a file from disk
        file: Any = client.files.upload("/path/to/your/document.pdf")
        print(f"File ID: {file.id}")
        print(f"Filename: {file.filename}")
        print(f"Size: {file.size} bytes")
        print(f"Created at: {file.created_at}")

    # # REMOVE: after fixed image
    #
    # def create_image(self):
    #     response = self.client.image.sample(
    #         image_format="base64",
    #         model=Groks.G2_I.api_name(),
    #          prompt=DataManager.read_prompt(),
    #     )
