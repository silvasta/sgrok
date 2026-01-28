from pathlib import Path
from typing import Any, Literal

from google.protobuf import json_format
from loguru import logger
from xai_sdk import Client
from xai_sdk.chat import Response, file, image, system, user
from xai_sdk.sync.chat import Chat

from sgrok.utils.path import PathGuard

from ..utils.print import printer
from .base_model import Model
from .data import DataManager
from .models import Groks


class xAIFiles:
    def __init__(self, data: DataManager):
        self.data: DataManager = data
        self.client = Client(self.data.config.from_env("XAI_API_KEY"))

    def upload_files(self):
        # Upload a file from disk
        # TODO: make consistet with gemini

        input_file_dir: Path = self.data.config.input_file_dir

        for input_file in input_file_dir.iterdir():
            if not input_file.is_file():
                logger.info(f"ignoring: {input_file}")
                continue

            logger.info(f"Uploading document: {input_file}")
            file: Any = self.client.files.upload(str(input_file))

            logger.success(f"File ID: {file.id}")
            logger.success(f"Filename: {file.filename}")
            logger.info(f"Size: {file.size} bytes")
            logger.info(f"Created at: {file.created_at}")

            PathGuard.rotate(
                source=input_file,
                target=input_file_dir
                / "uploaded"  # PARAM: rotate path for uploaded file
                / input_file.name,
                reset=False,
            )
            # PARAM: hardcoded print for files
            category = "Tex"
            printer.print(
                f"""
            LocalFile(
                    {file.id},
                    {file.filename},
                    {category},
            ),
            """
            )

    # TODO: create serialized list of objects with id, name path (category, topic)
    def show_uploaded_files(self):
        files: Any = self.client.files.list()
        printer.print(files)
        try:
            printer.success(f"Total: {len(files.data)}")
            for file in files.data:
                printer.print(f"'{file.id}':file_dir / '{file.filename}',")
        except Exception as e:
            logger.error(f"Not possible to get length: {e}")

    def file_preview(self, file_id: str, length: int = 100):
        content = self.client.files.content(file_id)
        # Content is returned as bytes
        printer.print(f"Content length: {len(content)} bytes")
        printer.print(f"Content preview: {content[:length]}")

    def delete_uploaded_files(self):
        files: Any = self.client.files.list()
        logger.info("Start deleting files")
        try:
            n_deleted = 0
            for file in files.data:
                delete_response: Any = self.client.files.delete(file.id)
                printer.print(f"Deleting File: {file.filename}")
                if delete_response.deleted:
                    logger.info(f"Deleted: {delete_response.id}")
                    n_deleted += 1
                else:
                    logger.error(f"Problem with  deleting: {delete_response.id}")
            printer.success(f"Deleted {n_deleted} of {len(files.data)}")
        except Exception as e:
            logger.error(f"Not possible to delete files:\n{e}")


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
        reasoning_effort: Literal["high", "low"] | None = None,
        store_messages: bool = True,  # WARNING: set store_messages to True
        topic: str | None = None,
    ):
        self.data: DataManager = data
        self.model: Groks = model
        self.load_client(timeout)
        # chat
        self.previous_response_id: str = self.data.get_previous_id(model)
        self.prepare_chat(store_messages, reasoning_effort)
        # load
        logger.info("Start assembling prompt")
        self.topic: str | None = topic
        self.assemble_prompt()

    def load_client(self, timeout):
        self.client = Client(
            api_key=self.data.config.from_env(key="XAI_API_KEY"), timeout=timeout
        )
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
            logger.debug(f"{self.model} using {self.previous_response_id=}")
            printer.title(
                f"{self.model.unique} is answering to previous response",
                "bold black on yellow",
            )
        if reasoning_effort:
            if not self.model.can_reasoning:
                logger.warning(f"Attempt to asign {reasoning_effort=} to {self.model=}")
            else:
                param |= {"reasoning_effort": reasoning_effort}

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
        for file_id in self.data.xai_files:
            # WARN: file_id not confirmed!
            self.chat.append(user(file(file_id)))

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

        return True  # TEST: is this fine for tqdm.gather?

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
            printer.print(usage_response)
            for key, value in usage_response:
                if isinstance(value, int):
                    usage[key] = value
                else:
                    logger.warning(f"Ignoring for usage: ({key=}, {value=})")
        except Exception as e:
            logger.error(f"Error for usage: {self.model.api_name}\n{e}")
        try:
            # usage calculation (still bugs... and not so important to let usage crash)
            self.model.usage_cost(token_usage=usage)  # prints by itself
        except Exception as e:
            logger.error(f"Error for usage calculcation: {self.model.api_name}\n{e}")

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
