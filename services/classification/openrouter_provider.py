"""
OpenRouter classification provider.
Calls an open-source vision-language model through OpenRouter's
OpenAI-compatible API to tag a product image with structured catalogue
attributes. The model id is passed in at construction time so the same
class serves as both the primary and fallback provider (see service.py) --
and, later, a paid model, by changing only the model string in config.py.
"""

import base64
import io
import json
from PIL import Image

from services.classification.base_provider import ClassificationProvider


class OpenRouterProvider(ClassificationProvider):
    """Classification using an OpenRouter-hosted vision-language model."""

    def __init__(self, model_id: str, display_name: str):
        self._model_id = model_id
        self._display_name = display_name
        self._client = None

    @property
    def name(self) -> str:
        return self._display_name

    def _get_client(self):
        """Lazy-init the OpenAI-compatible client pointed at OpenRouter."""
        if self._client is None:
            from openai import OpenAI

            from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL

            if not OPENROUTER_API_KEY:
                raise RuntimeError("OPENROUTER_API_KEY is not set")

            self._client = OpenAI(
                base_url=OPENROUTER_BASE_URL,
                api_key=OPENROUTER_API_KEY,
            )
        return self._client

    @staticmethod
    def _image_to_data_url(image: Image.Image) -> str:
        buffer = io.BytesIO()
        image.convert("RGB").save(buffer, format="JPEG", quality=90)
        encoded = base64.b64encode(buffer.getvalue()).decode("utf-8")
        return f"data:image/jpeg;base64,{encoded}"

    @staticmethod
    def _parse_json(raw_content: str) -> dict:
        """Strip markdown code fences (some models add them despite instructions) and parse."""
        cleaned = raw_content.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.strip("`")
            if cleaned.lower().startswith("json"):
                cleaned = cleaned[4:]
            cleaned = cleaned.strip()
        return json.loads(cleaned)

    def classify(self, image: Image.Image) -> dict:
        from config import CLASSIFICATION_PROMPT, OPENROUTER_MAX_TOKENS

        client = self._get_client()
        data_url = self._image_to_data_url(image)

        response = client.chat.completions.create(
            model=self._model_id,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": CLASSIFICATION_PROMPT},
                        {"type": "image_url", "image_url": {"url": data_url}},
                    ],
                }
            ],
            temperature=0,
            max_tokens=OPENROUTER_MAX_TOKENS,
        )

        raw_content = response.choices[0].message.content
        return self._parse_json(raw_content)
