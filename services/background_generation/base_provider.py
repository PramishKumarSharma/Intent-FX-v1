"""
Abstract base class for background-generation providers.
All providers must implement this interface.
"""

from abc import ABC, abstractmethod
from PIL import Image


class BackgroundGenerationProvider(ABC):
    """Interface for scene-prompt-to-background-image providers."""

    @abstractmethod
    def generate(self, scene_prompt: str) -> Image.Image:
        """
        Generate a background scene image from a text prompt.

        Args:
            scene_prompt: short visual description (e.g. "a sunlit sandy
                beach with a turquoise sea view").

        Returns:
            PIL Image (RGB).
        """
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable provider name for display and logging."""
        pass
