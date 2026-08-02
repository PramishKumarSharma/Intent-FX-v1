"""
Background removal service orchestrator.
Attempts BiRefNet first, falls back to rembg on failure.
"""

from PIL import Image

from services.background_removal.birefnet_provider import BiRefNetProvider
from services.background_removal.rembg_provider import RembgProvider


class BackgroundRemovalService:
    """
    Orchestrates background removal with automatic provider fallback.

    Primary: BiRefNet (high quality, requires torch/transformers)
    Fallback: rembg (lighter weight, always available)
    """

    def __init__(self):
        self._birefnet = None
        self._rembg = None

    @property
    def birefnet_provider(self) -> BiRefNetProvider:
        if self._birefnet is None:
            self._birefnet = BiRefNetProvider()
        return self._birefnet

    @property
    def rembg_provider(self) -> RembgProvider:
        if self._rembg is None:
            self._rembg = RembgProvider()
        return self._rembg

    def process(self, image: Image.Image) -> dict:
        """
        Remove background from an image using the best available provider.

        Args:
            image: Input PIL Image (RGB).

        Returns:
            dict with keys:
                - image: PIL Image with transparent background (RGBA)
                - provider: str, name of the provider used
                - status: str, "success" or "fallback"
                - fallback_reason: str, reason for fallback (only when status="fallback")
        """
        # Try BiRefNet first
        try:
            result_image = self.birefnet_provider.remove_background(image)
            return {
                "image": result_image,
                "provider": "BiRefNet",
                "status": "success",
            }
        except Exception as e:
            birefnet_error = str(e)

        # Fallback to rembg
        try:
            result_image = self.rembg_provider.remove_background(image)
            return {
                "image": result_image,
                "provider": "rembg",
                "status": "fallback",
                "fallback_reason": birefnet_error,
            }
        except Exception as e:
            raise RuntimeError(
                f"All background removal providers failed.\n"
                f"BiRefNet error: {birefnet_error}\n"
                f"rembg error: {str(e)}"
            )
