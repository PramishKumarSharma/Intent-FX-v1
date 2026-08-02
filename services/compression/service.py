"""
Image compression service orchestrator.
Resizes oversized images, then attempts WebP first, falling back to
optimized PNG on failure (mirrors the fallback pattern used by
services/background_removal/service.py).
"""

from PIL import Image

from config import MAX_IMAGE_DIMENSION, WEBP_QUALITY
from services.compression.webp_provider import WebPProvider
from services.compression.png_provider import OptimizedPNGProvider


class CompressionService:
    """
    Orchestrates image compression with automatic provider fallback.

    Primary: WebP (best size/quality tradeoff, alpha-safe)
    Fallback: Optimized PNG (lossless, always available via Pillow)
    """

    def __init__(self):
        self._webp = WebPProvider()
        self._png = OptimizedPNGProvider()

    @staticmethod
    def _resize_if_needed(image: Image.Image, max_dimension: int) -> Image.Image:
        """Downscale so the longest side is <= max_dimension, preserving aspect ratio."""
        width, height = image.size
        longest_side = max(width, height)

        if longest_side <= max_dimension:
            return image

        scale = max_dimension / longest_side
        new_size = (round(width * scale), round(height * scale))
        return image.resize(new_size, Image.LANCZOS)

    def process(
        self,
        image: Image.Image,
        quality: int = WEBP_QUALITY,
        max_dimension: int = MAX_IMAGE_DIMENSION,
    ) -> dict:
        """
        Compress an image using the best available provider.

        Args:
            image: Input PIL Image (RGB or RGBA).
            quality: Encoder quality, 1-100.
            max_dimension: Longest side is downscaled to this many pixels
                before encoding, if larger.

        Returns:
            dict with keys:
                - bytes: compressed image bytes
                - extension: str, output file extension (e.g. ".webp")
                - mime_type: str
                - provider: str, name of the provider used
                - status: str, "success" or "fallback"
                - fallback_reason: str, present only when status="fallback"
                - uncompressed_size_bytes: int, size of the raw decoded pixel
                    buffer (not the original upload's file size, which this
                    service never sees -- it only receives a decoded Image)
                - compressed_size_bytes: int
                - compression_ratio: float, compressed/uncompressed (lower is better)
                - dimensions: (width, height) of the encoded output
        """
        uncompressed_size_bytes = len(image.tobytes())
        resized = self._resize_if_needed(image, max_dimension)

        try:
            output_bytes = self._webp.compress(resized, quality)
            provider = self._webp
            status = "success"
            fallback_reason = None
        except Exception as e:
            webp_error = str(e)
            try:
                output_bytes = self._png.compress(resized, quality)
                provider = self._png
                status = "fallback"
                fallback_reason = webp_error
            except Exception as png_e:
                raise RuntimeError(
                    f"All compression providers failed.\n"
                    f"WebP error: {webp_error}\n"
                    f"PNG error: {str(png_e)}"
                )

        result = {
            "bytes": output_bytes,
            "extension": provider.extension,
            "mime_type": provider.mime_type,
            "provider": provider.name,
            "status": status,
            "uncompressed_size_bytes": uncompressed_size_bytes,
            "compressed_size_bytes": len(output_bytes),
            "compression_ratio": len(output_bytes) / uncompressed_size_bytes,
            "dimensions": resized.size,
        }
        if fallback_reason is not None:
            result["fallback_reason"] = fallback_reason
        return result
