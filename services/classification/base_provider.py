"""
Abstract base class for classification providers.
All providers must implement this interface.
"""

from abc import ABC, abstractmethod
from PIL import Image


class ClassificationProvider(ABC):
    """Interface for product image classification providers."""

    @abstractmethod
    def classify(self, image: Image.Image) -> dict:
        """
        Classify a product image into structured catalogue attributes.

        Args:
            image: Input PIL Image.

        Returns:
            dict of attributes (category, subcategory, primary_color,
            gender, pattern, material, style, occasion, season, confidence).
        """
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable provider name for display and logging."""
        pass
