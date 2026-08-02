"""
Background-generation service orchestrator.
Generates a background scene image for a given prompt via OpenRouter,
caching results on disk so the same intent never regenerates a background
twice.
"""

import re

from PIL import Image

from config import BACKGROUNDS_DIR, OPENROUTER_IMAGE_MODEL
from services.background_generation.openrouter_provider import OpenRouterImageProvider


class BackgroundGenerationService:
    """Generates and caches intent-matched background scenes."""

    def __init__(self):
        self._provider = OpenRouterImageProvider(OPENROUTER_IMAGE_MODEL, "openrouter")

    @staticmethod
    def _slugify(scene_prompt: str) -> str:
        slug = re.sub(r"[^a-z0-9]+", "-", scene_prompt.lower()).strip("-")
        return slug or "background"

    def process(self, scene_prompt: str) -> dict:
        """
        Get or generate a background image for a scene prompt.

        Args:
            scene_prompt: short visual description of the desired scene.

        Returns:
            dict with keys:
                - image: PIL Image (RGB)
                - cache_path: Path to the cached PNG on disk
                - status: "cached" or "generated"
        """
        cache_path = BACKGROUNDS_DIR / f"{self._slugify(scene_prompt)}.png"

        if cache_path.exists():
            return {
                "image": Image.open(cache_path).convert("RGB"),
                "cache_path": cache_path,
                "status": "cached",
            }

        image = self._provider.generate(scene_prompt)
        image.save(cache_path, format="PNG")
        return {"image": image, "cache_path": cache_path, "status": "generated"}
