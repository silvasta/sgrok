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


class Gemini(Model):
    # - - - __init__ - - - #
    model: Geminis
    previous_response_id: str | None = None
    # - - - load_client - - - #
    client: Client
    # - - -  load_chat - - - #
    chat: Chat
    # - - - Fire - - - #
    response: GenerateContentResponse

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
        self.previous_response_id: str = self.data.get_previous_id(model)
        self.prepare_chat(thinking_budget)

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

    def fire(self):
        """Assemble prompt and release"""

        logger.info("Start assembling prompt")
        self.attach_role()
        self.attach_prompt()
        self.attach_image()
        # TODO: attach_files()

        logger.info("Fire")
        self.response: GenerateContentResponse = self.client.models.generate_content(
            model=self.model.api_name,
            contents=self.contents,
            config=types.GenerateContentConfig(**self.content_config),
        )

        logger.info("Got response, start processing...")
        self.process_response()

        # NOTE: idea 2, propably for single shot
        # self.response: GenerateContentResponse = self.chat.send_message(
        #     self.data.prompt,
        #     config,)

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
        try:
            full_response: str = str(self.response)
        except Exception as e:
            logger.error(f"Error for {self.model.api_name}\n{e}")

        try:
            printer.title("Response Content", style="write")
            if self.response.text is None:
                logger.error(f"Fail with content! {self.model=}")
                content = "nothing useful..."
            else:
                content = self.response.text
            printer.md(content)

            if self.response.response_id is None:
                logger.error(f"Fail with response_id! {self.model=}")
                id = "FAIL"
            else:
                id: str = self.response.response_id

            if self.response.usage_metadata is None:
                logger.error(f"Fail with usage_metadata! {self.model=}")
                usage = {}
            else:
                usage: dict[str, int] = self.response.usage_metadata.to_json_dict()
                # INFO: useful? usage: dict = self.response.to_json_dict()
                # thougths_token = self.response.usage_metadata.thoughts_token_count
                # candidates_token = self.response.usage_metadata.candidates_token_count
            printer.print(usage)

            self.data.process_response(
                id=id,
                model=self.model,
                usage=usage,
                content=content,
                full_response=full_response,
            )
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
