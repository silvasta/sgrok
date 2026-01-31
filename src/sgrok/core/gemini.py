from pathlib import Path

from google import genai
from google.genai import Client, types
from google.genai.chats import Chat
from google.genai.types import GenerateContentResponse
from loguru import logger

from ..utils.print import printer
from .base_model import Model
from .data import DataManager
from .models import Geminis

# TODO: class googleFiles:


class Gemini(Model):
    # - - - __init__ - - - #
    model: Geminis
    previous_response_id: str | None = None
    # - - - load_client - - - #
    client: Client
    # - - - Fire - - - #
    response: GenerateContentResponse
    topic: str | None = None  # for loops where topic changes during execution

    def __init__(
        self,
        data: DataManager,
        model: Geminis,
        thinking_budget: int | None = -1,  # -1 = dynamic, 0 = off, 1024 = high
        topic: str | None = None,
    ):
        self.data: DataManager = data
        self.model: Geminis = model
        self.topic: str | None = topic
        self.load_client()
        # chat
        self.previous_response_id: str = self.data.get_previous_id(model)
        self.prepare_chat(thinking_budget)
        logger.info("Start assembling prompt")
        self.assemble_prompt()

    def load_client(self):
        self.client = Client(api_key=self.data.config.from_env(key="GEMINI_API_KEY"))
        logger.debug("Client loaded")

    def prepare_chat(self, thinking_budget: int | None):
        self.contents: list = []
        self.content_config: dict = {}
        if thinking_budget:
            self.content_config |= {
                "thinking_config": types.ThinkingConfig(
                    thinking_budget=thinking_budget
                ),
            }
        if self.previous_response_id:
            # WARN: somehow to declare gemini previous_response_id?
            # param |= {
            #     "previous_response_id": self.previous_response_id, }
            logger.debug(f"{self.model} using {self.previous_response_id=}")
            printer.title(
                f"{self.model.unique} is answering to previous response",
                "bold black on yellow",
            )

    def attach_role(self):
        role: str = self.data.system_role
        self.content_config |= {"system_instruction": role}

    def attach_prompt(self):
        prompt: str = self.data.prompt
        self.contents.append(prompt)

    def attach_images(self):
        # TEST: load images to gemini, jpeg?
        for i in self.data.bytes_images:
            self.contents.append(
                types.Part.from_bytes(data=i, mime_type="image/jpeg"),  # TEST: jpeg?
            )

    def attach_files(self):
        for local_file in self.data.files:
            if local_file.g_uri is not None:
                logger.info(
                    f"{local_file.topic=}, {local_file.name}, {local_file.x_id}"
                )
                file_part = types.Part.from_uri(
                    file_uri=local_file.g_uri,
                    mime_type=local_file.g_mime_type,
                )
                self.contents.append(file_part)
            else:
                logger.warning(f"Ignoring {local_file.name}, no valid g_id!")

                direct_from_local_path = False
                # NOTE: how to make a swich?
                if direct_from_local_path:
                    self.contents.append(
                        types.Part.from_bytes(
                            data=local_file.read_bytes(),
                            mime_type="application/pdf",
                        )
                    )

    def assemble_prompt(self):
        self.attach_role()
        self.attach_prompt()
        self.attach_images()
        self.attach_files()

    def thunder(self):
        logger.info("Fire")
        self.response: GenerateContentResponse = self.client.models.generate_content(
            model=self.model.api_name,
            contents=self.contents,
            config=types.GenerateContentConfig(**self.content_config),
        )
        logger.info("Got response, start processing...")
        self.process_response()

    def fire(self):
        """Assemble prompt and release"""

        logger.info("Fire")
        self.response: GenerateContentResponse = self.client.models.generate_content(
            model=self.model.api_name,
            contents=self.contents,
            config=types.GenerateContentConfig(**self.content_config),
        )
        logger.info("Got response, start processing...")
        self.process_response()

    def process_response(self):
        try:
            full_response: str = str(self.response)

            printer.title(f"Response Content ({self.model.unique})", style="write")
            content: str = self.response.text or ""
            printer.md(content)
        except Exception as e:
            logger.error(f"Error for content: {self.model.api_name}\n{e}")

        if self.response.response_id is None:
            logger.error(f"Fail with response_id! {self.model=}")
            id = "FAIL"
        else:
            id: str = self.response.response_id

        usage: dict[str, int] = {}
        try:
            if self.response.usage_metadata is None:
                logger.error(f"Fail with usage_metadata! {self.model=}")
            else:
                for key, value in self.response.usage_metadata:
                    if isinstance(value, int):
                        usage[key] = value
                    else:
                        logger.warning(f"Ignoring for usage: ({key=}, {value=})")

            #      NOTE: form response := {
            #     'candidates_token_count': 64,
            #     'prompt_token_count': 35,
            #     'prompt_tokens_details': [{'modality': 'TEXT', 'token_count': 35}],
            #     'thoughts_token_count': 501,
            #     'total_token_count': 600 }

        except Exception as e:
            logger.error(f"Error for usage: {self.model.api_name}\n{e}")

            printer.print(usage)

        try:
            self.data.process_response(
                id=id,
                model=self.model,
                usage=usage,
                content=content,
                full_response=full_response,
                topic=self.topic,
            )
        except Exception as e:
            logger.error(f"Error for tree {self.model.api_name}\n{e}")
            # WARN: write here content, etc directly?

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
