"""
Abstract base class for intent-mapping providers.
All providers must implement this interface.
"""

from abc import ABC, abstractmethod


class IntentMappingProvider(ABC):
    """Interface for query-intent-to-catalogue-taxonomy mapping providers."""

    @abstractmethod
    def map_intent(self, query: str, vocabulary: dict) -> dict:
        """
        Map a free-text search query onto the catalogue's actual taxonomy.

        Args:
            query: free-text search intent (e.g. "beach wear").
            vocabulary: dict of distinct attribute values present in the
                catalogue, e.g. {"category": [...], "style": [...]}.

        Returns:
            dict with keys: matched_article_types, matched_occasions,
            matched_styles, background_scene_prompt.
        """
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable provider name for display and logging."""
        pass
