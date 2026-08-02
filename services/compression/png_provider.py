"""
Optimized PNG compression provider.
Lossless fallback using Pillow's built-in zlib optimizer. Used when WebP
encoding fails, or when a caller needs guaranteed lossless output.
"""

import io
from PIL import Image

from services.compression.base_provider import ImageCompressionProvider


class OptimizedPNGProvider(ImageCompressionProvider):
    """Lossless compression using optimized PNG (zlib via Pillow)."""

    @property
    def name(self) -> str:
        return "png"

    @property
    def extension(self) -> str:
        return ".png"

    @property
    def mime_type(self) -> str:
        return "image/png"

    def compress(self, image: Image.Image, quality: int) -> bytes:
        """
        Encode using optimized PNG. `quality` is ignored (PNG is lossless);
        it is accepted so this provider is interchangeable with others.

        Args:
            image: Input PIL Image (RGB or RGBA).
            quality: Unused, kept for interface compatibility.

        Returns:
            PNG-encoded bytes.
        """
        buffer = io.BytesIO()
        image.save(
            buffer,
            format="PNG",
            optimize=True,
            compress_level=9,
        )
        return buffer.getvalue()
