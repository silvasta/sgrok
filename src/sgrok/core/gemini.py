import os

from google.genai import Client
from loguru import logger

from .base_model import Model
from .models import Geminis


class Gemini(Model):
    model: Geminis
    client: Client
    # response: Response

    def __init__(self, model: Geminis, role=None):
        self.model: Geminis = model

    def load_client(self):
        # MOVE: load_client to Model
        self.client = Client(api_key=os.getenv(key="GEMINI_API_KEY"))
        logger.debug("Client loaded")

    # NOTE: load_chat

    # NOTE: attach_role

    def fire(self):
        response = self.client.models.generate_content(
            model="gemini-3-flash-preview",
            contents="Explain how GEMINI API works in a few words",
        )
        print(response)
