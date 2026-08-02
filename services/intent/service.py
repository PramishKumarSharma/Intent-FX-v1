"""
Intent-mapping service orchestrator.
Attempts a primary open-source model via OpenRouter, falling back to a
secondary open-source model on failure. Mirrors the fallback pattern used
by services/classification/service.py.
"""

from config import OPENROUTER_PRIMARY_MODEL, OPENROUTER_FALLBACK_MODEL
from services.intent.openrouter_provider import OpenRouterProvider


class IntentMappingService:
    """
    Orchestrates intent mapping with automatic provider fallback.

    Primary: OPENROUTER_PRIMARY_MODEL
    Fallback: OPENROUTER_FALLBACK_MODEL
    """

    def __init__(self):
        self._primary = OpenRouterProvider(OPENROUTER_PRIMARY_MODEL, "openrouter:primary")
        self._fallback = OpenRouterProvider(OPENROUTER_FALLBACK_MODEL, "openrouter:fallback")

    def process(self, query: str, vocabulary: dict) -> dict:
        """
        Map a free-text query onto the catalogue taxonomy.

        Args:
            query: free-text search intent (e.g. "beach wear").
            vocabulary: distinct attribute values present in the catalogue.

        Returns:
            dict with keys:
                - mapping: dict (matched_article_types, matched_occasions,
                    matched_styles, background_scene_prompt)
                - provider: str, name of the provider used
                - model: str, OpenRouter model id used
                - status: str, "success" or "fallback"
                - fallback_reason: str, present only when status="fallback"
        """
        try:
            mapping = self._primary.map_intent(query, vocabulary)
            return {
                "mapping": mapping,
                "provider": self._primary.name,
                "model": OPENROUTER_PRIMARY_MODEL,
                "status": "success",
            }
        except Exception as e:
            primary_error = str(e)

        try:
            mapping = self._fallback.map_intent(query, vocabulary)
            return {
                "mapping": mapping,
                "provider": self._fallback.name,
                "model": OPENROUTER_FALLBACK_MODEL,
                "status": "fallback",
                "fallback_reason": primary_error,
            }
        except Exception as e:
            raise RuntimeError(
                f"All intent-mapping providers failed.\n"
                f"Primary error: {primary_error}\n"
                f"Fallback error: {str(e)}"
            )
