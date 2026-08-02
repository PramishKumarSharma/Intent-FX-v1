"""
Abstract base class for background removal providers.
All providers must implement this interface.
"""

from abc import ABC, abstractmethod
from PIL import Image


class BackgroundRemovalProvider(ABC):
    """Interface for background removal providers."""

    @abstractmethod
    def remove_background(self, image: Image.Image) -> Image.Image:
        """
        Remove the background from a PIL Image.

        Args:
            image: Input PIL Image (RGB).

        Returns:
            PIL Image with transparent background (RGBA).
        """
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable provider name for display and logging."""
        pass
