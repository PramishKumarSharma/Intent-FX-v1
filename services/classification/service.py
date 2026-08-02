"""
Classification service orchestrator.
Attempts a primary open-source vision model via OpenRouter, falling back
to a secondary open-source model on failure (invalid JSON, rate limit,
model unavailable, etc). Mirrors the fallback pattern used by
services/background_removal/service.py and services/compression/service.py.
"""

from PIL import Image

from config import OPENROUTER_PRIMARY_MODEL, OPENROUTER_FALLBACK_MODEL
from services.classification.openrouter_provider import OpenRouterProvider


class ClassificationService:
    """
    Orchestrates product classification with automatic provider fallback.

    Primary: OPENROUTER_PRIMARY_MODEL (open-source vision model)
    Fallback: OPENROUTER_FALLBACK_MODEL (different open-source vision model)
    """

    def __init__(self):
        self._primary = OpenRouterProvider(OPENROUTER_PRIMARY_MODEL, "openrouter:primary")
        self._fallback = OpenRouterProvider(OPENROUTER_FALLBACK_MODEL, "openrouter:fallback")

    def process(self, image: Image.Image) -> dict:
        """
        Classify an image using the best available provider.

        Args:
            image: Input PIL Image.

        Returns:
            dict with keys:
                - attributes: dict of catalogue attributes
                - provider: str, name of the provider used
                - model: str, OpenRouter model id used
                - status: str, "success" or "fallback"
                - fallback_reason: str, present only when status="fallback"
        """
        try:
            attributes = self._primary.classify(image)
            return {
                "attributes": attributes,
                "provider": self._primary.name,
                "model": OPENROUTER_PRIMARY_MODEL,
                "status": "success",
            }
        except Exception as e:
            primary_error = str(e)

        try:
            attributes = self._fallback.classify(image)
            return {
                "attributes": attributes,
                "provider": self._fallback.name,
                "model": OPENROUTER_FALLBACK_MODEL,
                "status": "fallback",
                "fallback_reason": primary_error,
            }
        except Exception as e:
            raise RuntimeError(
                f"All classification providers failed.\n"
                f"Primary error: {primary_error}\n"
                f"Fallback error: {str(e)}"
            )
