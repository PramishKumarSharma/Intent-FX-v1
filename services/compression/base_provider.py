"""
Abstract base class for image compression providers.
All providers must implement this interface.
"""

from abc import ABC, abstractmethod
from PIL import Image


class ImageCompressionProvider(ABC):
    """Interface for image compression providers."""

    @abstractmethod
    def compress(self, image: Image.Image, quality: int) -> bytes:
        """
        Encode a PIL Image into compressed bytes.

        Args:
            image: Input PIL Image (RGB or RGBA).
            quality: Encoder quality, 1-100 (higher = larger/better).

        Returns:
            Encoded image bytes.
        """
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable provider name for display and logging."""
        pass

    @property
    @abstractmethod
    def extension(self) -> str:
        """File extension for the encoded output, including the dot (e.g. '.webp')."""
        pass

    @property
    @abstractmethod
    def mime_type(self) -> str:
        """MIME type for the encoded output (e.g. 'image/webp')."""
        pass
