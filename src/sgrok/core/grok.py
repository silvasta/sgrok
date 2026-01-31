from typing import Literal

from google.protobuf import json_format
from loguru import logger
from xai_sdk import Client
from xai_sdk.chat import Response, file, image, system, user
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
    client: Client
    # - - -  load_chat - - - #
    chat: Chat
    # - - - Fire - - - #
    response: Response
    topic: str | None = None  # for loops where topic changes during execution

    def __init__(
        self,
        data: DataManager,
        model: Groks,
        timeout: int = 3600,
        store_messages: bool = True,  # WARNING: set store_messages to True
        topic: str | None = None,
    ):
        self.data: DataManager = data
        self.model: Groks = model
        self.topic: str | None = topic
        self.load_client(timeout)
        # chat
        self.previous_response_id: str = self.data.get_previous_id(model)
        self.prepare_chat(store_messages)
        # load
        logger.info("Start assembling prompt")
        self.assemble_prompt()

    def load_client(self, timeout):
        self.client = Client(
            api_key=self.data.config.from_env(key="XAI_API_KEY"), timeout=timeout
        )
        logger.debug("Client loaded")

    def prepare_chat(self, store_messages: bool):
        param: dict = {
            "model": self.model.api_name,
            "store_messages": store_messages,
        }
        if self.previous_response_id:
            param |= {
                "previous_response_id": self.previous_response_id,
            }
            logger.debug(f"{self.model} using {self.previous_response_id=}")
            printer.title(
                f"{self.model.unique} is answering to previous response",
                "bold black on yellow",
            )

        self.chat: Chat = self.client.chat.create(**param)
        logger.debug(f"{param=}")

    def attach_role(self):
        role: str = self.data.system_role
        self.chat.append(system(role))

    def attach_prompt(self):
        prompt: str = self.data.prompt
        self.chat.append(user(prompt))

    def attach_images(self):
        for i in self.data.base64_images:
            # TEST: load images to grok, jpeg?
            self.chat.append(
                user(image(image_url=f"data:image/jpeg;base64,{i}")),
            )

    def attach_files(self):
        for local_file in self.data.files:
            if local_file.x_id is None:
                logger.warning(f"Ignoring {local_file.name}, no valid x_id!")
            else:
                logger.info(
                    f"{local_file.topic=}, {local_file.name}, {local_file.x_id}"
                )
                self.chat.append(user(local_file.x_id))

    def assemble_prompt(self):
        self.attach_role()
        self.attach_prompt()
        self.attach_images()
        self.attach_files()

    def fire(self):
        """Assemble prompt and release"""

        logger.info("Fire")
        self.response: Response = self.chat.sample()

        logger.info("Got response, start processing...")
        self.process_response()

    def process_response(self):
        try:
            full_response: str = str(self.response)

            printer.title(f"Response Content ({self.model.unique})", style="write")
            content: str = self.response.content
            printer.md(content)
        except Exception as e:
            logger.error(f"Error for content: {self.model.api_name}\n{e}")

        usage: dict[str, int] = {}
        try:
            usage_response = json_format.MessageToDict(self.response.usage)
            logger.debug(f"{self.model.unique} {usage_response=}")
            printer.print(usage_response)
            for key, value in usage_response.items():
                if isinstance(value, int):
                    usage[key] = value
                else:
                    logger.warning(f"Ignoring for usage: ({key=}, {value=})")
        except Exception as e:
            logger.error(f"Usage {self.model.unique}: {e}")
        try:
            # usage calculation (still bugs... and not so important to let usage crash)
            self.model.usage_cost(token_usage=usage)  # prints by itself
        except Exception as e:
            logger.error(f"Usage calculcation {self.model.unique}: {e}")

        try:
            self.data.process_response(
                id=self.response.id,
                model=self.model,
                usage=usage,
                content=content,
                full_response=full_response,
                topic=self.topic,
            )

        except Exception as e:
            logger.error(f"Error for tree {self.model.api_name}\n{e}")
            # WARN: write here content, etc directly?

        logger.info(f"End of {self.model}")

    # # REMOVE: after fixed image
    #
    # def create_image(self):
    #     response = self.client.image.sample(
    #         image_format="base64",
    #         model=Groks.G2_I.api_name(),
    #          prompt=DataManager.read_prompt(),
    #     )
