from sgrok.cli.show import config
import os
from pathlib import Path

from google import genai
from google.genai import Client, types
from google.genai.chats import Chat
from google.genai.types import GenerateContentResponse
from loguru import logger
from PIL import Image

from ..utils.print import printer
from .base_model import Model
from .data import DataManager
from .models import Geminis


class Gemini(Model):
    model: Geminis
    data: DataManager
    # - - - load_client - - - #
    client: Client
    # - - -  load_chat - - - #
    chat: Chat
    # - - - Fire - - - #
    thinking_budget: int = -1  # -1 = dynamic, 0 = off, 1024 = high

    def __init__(
        self,
        data: DataManager,
        model: Geminis,
        thinking_budget: int | None = -1,  # -1 = dynamic, 0 = off, 1024 = high
    ):
        self.data: DataManager = data
        self.model: Geminis = model
        self.load_client()
        # chat
        # NOTE: previous_response_id
        self.prepare_chat()
        self.thinking_budget: int = thinking_budget

    def load_client(self):
        self.client = Client(api_key=os.getenv(key="GEMINI_API_KEY"))
        logger.debug("Client loaded")

    def prepare_chat(self):
        self.contents: list = []
        self.content_config: dict = {}
        if self.thinking_budget:
            self.content_config |= {
                "thinking_config": types.ThinkingConfig(
                    thinking_budget=self.thinking_budget
                )
            }

    def fire(self):
        """Assemble prompt and release"""
        self.attach_role()
        self.attach_prompt()
        self.attach_image()

        self.response: GenerateContentResponse = self.client.models.generate_content(
            model=self.model.api_name,
            contents=self.contents,
            config=types.GenerateContentConfig(**self.content_config),
        )
        # NOTE: idea 2, propably for single shot
        # self.response: GenerateContentResponse = self.chat.send_message(
        #     self.data.prompt,
        #     config,
        # )
        self.process_response()

    def attach_role(self):
        role: str = self.data.system_role
        self.content_config |= {"system_instruction": role}

    def attach_prompt(self):
        prompt: str = self.data.prompt
        self.contents.append(prompt)

    def attach_image(self):
        # WARNING: this are base64! probably raw image path fine
        for i in self.data.input_images:
            # NOTE: use this: image = Image.open("/path/to/organ.png")
            self.contents.append(i)

    def process_response(self):
        # NEXT: gemini response
        try:
            printer.print(self.response)
            printer.success("Response Content")
            content = self.response.text
            printer.print(content)
            # transform protocol buffer to dict
            usage = self.response.usage_metadata
            thougths_token = self.response.usage_metadata.thoughts_token_count
            candidates_token = self.response.usage_metadata.candidates_token_count
            printer.print(f"{usage=}")
            printer.print(f"{thougths_token=}")
            printer.print(f"{candidates_token=}")

            full_response: str = str(self.response)
            print(full_response)
        except Exception as e:
            logger.error(f"Error for {self.model.api_name}")
            logger.error(e)

    def demo_pdf(self):
        client = genai.Client()

        # Retrieve and encode the PDF byte
        filepath = Path("file.pdf")

        prompt = "Summarize this document"
        response = client.models.generate_content(
            model="gemini-3-flash-preview",
            contents=[
                types.Part.from_bytes(
                    data=filepath.read_bytes(),
                    mime_type="application/pdf",
                ),
                prompt,
            ],
        )
        print(response.text)

    def pdf2(self):
        client = genai.Client()

        # Retrieve and encode the PDF byte
        file_path = Path("large_file.pdf")

        # Upload the PDF using the File API
        sample_file = client.files.upload(
            file=file_path,
        )

        prompt = "Summarize this document"

        response = client.models.generate_content(
            model="gemini-3-flash-preview",
            contents=[sample_file, "Summarize this document"],
        )
        print(response.text)
