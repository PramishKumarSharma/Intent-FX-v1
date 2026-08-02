"""
WebP compression provider.
Uses Pillow's built-in libwebp bindings (open-source, BSD-licensed).
Lossy, alpha-aware (RGBA-safe), and typically 25-35% smaller than
equivalent-quality JPEG/PNG output -- the right default for catalogue
images coming out of background removal (which are RGBA).
"""

import io
from PIL import Image

from services.compression.base_provider import ImageCompressionProvider


class WebPProvider(ImageCompressionProvider):
    """Lossy compression using WebP (libwebp via Pillow)."""

    @property
    def name(self) -> str:
        return "webp"

    @property
    def extension(self) -> str:
        return ".webp"

    @property
    def mime_type(self) -> str:
        return "image/webp"

    def compress(self, image: Image.Image, quality: int) -> bytes:
        """
        Encode using WebP. Preserves alpha channel when present.

        Args:
            image: Input PIL Image (RGB or RGBA).
            quality: 1-100.

        Returns:
            WebP-encoded bytes.
        """
        buffer = io.BytesIO()
        image.save(
            buffer,
            format="WEBP",
            quality=quality,
            method=6,  # slowest/best compression effort Pillow exposes
        )
        return buffer.getvalue()
