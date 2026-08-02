"""
OpenRouter background-generation provider.
Calls an image-generation-capable model through OpenRouter's chat
completions endpoint using the `modalities` field, per OpenRouter's
documented mechanism for image-output models (e.g. Gemini image models).

Verified live against google/gemini-2.5-flash-image (see config.py):
`modalities=["image", "text"]`, image read back from
`message.images[0].image_url.url`, returns a 1024x1024 PNG.
"""

import base64
import io
from PIL import Image

from services.background_generation.base_provider import BackgroundGenerationProvider


class OpenRouterImageProvider(BackgroundGenerationProvider):
    """Background generation using an OpenRouter-hosted image model."""

    def __init__(self, model_id: str, display_name: str):
        self._model_id = model_id
        self._display_name = display_name
        self._client = None

    @property
    def name(self) -> str:
        return self._display_name

    def _get_client(self):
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

    def generate(self, scene_prompt: str) -> Image.Image:
        client = self._get_client()

        response = client.chat.completions.create(
            model=self._model_id,
            messages=[{"role": "user", "content": scene_prompt}],
            modalities=["image", "text"],
        )

        message = response.model_dump()["choices"][0]["message"]
        images = message.get("images") or []
        if not images:
            raise RuntimeError(f"{self._model_id} returned no image")

        data_url = images[0]["image_url"]["url"]
        _, encoded = data_url.split(",", 1)
        image_bytes = base64.b64decode(encoded)
        return Image.open(io.BytesIO(image_bytes)).convert("RGB")
