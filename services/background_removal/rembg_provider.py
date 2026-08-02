"""
rembg background removal provider.
Lightweight fallback using the U²-Net model via the rembg library.
"""

import io
from PIL import Image

from services.background_removal.base_provider import BackgroundRemovalProvider


class RembgProvider(BackgroundRemovalProvider):
    """Background removal using rembg (U²-Net based)."""

    @property
    def name(self) -> str:
        return "rembg"

    def remove_background(self, image: Image.Image) -> Image.Image:
        """
        Remove background using rembg.

        Args:
            image: Input PIL Image (RGB).

        Returns:
            PIL Image with transparent background (RGBA).
        """
        from rembg import remove

        # Convert PIL Image to bytes
        input_buffer = io.BytesIO()
        image.save(input_buffer, format="PNG")
        input_bytes = input_buffer.getvalue()

        # Process with rembg
        output_bytes = remove(input_bytes)

        # Convert back to PIL Image
        output_image = Image.open(io.BytesIO(output_bytes)).convert("RGBA")

        return output_image
