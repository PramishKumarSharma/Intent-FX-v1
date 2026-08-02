"""
Catalogue ingest pipeline.
Chains background removal, compression, and classification into a single
step: raw SKU image -> background-removed (RGBA) -> compressed output ->
classified attributes -> persisted metadata record.
"""

from datetime import datetime, timezone
from pathlib import Path
from typing import Optional, Union

from PIL import Image

from config import PROCESSED_DIR
from services.background_removal.service import BackgroundRemovalService
from services.classification.service import ClassificationService
from services.compression.service import CompressionService
from services.storage.metadata_store import MetadataStore


class IngestPipeline:
    """
    Orchestrates the full ingest flow for a single SKU image:
      1. Background removal (BiRefNet -> rembg fallback)
      2. Compression (WebP -> PNG fallback)
      3. Classification (OpenRouter primary -> fallback model)
      4. Optional write-through: processed image to PROCESSED_DIR,
         metadata record to METADATA_DIR
    """

    def __init__(self):
        self._bg_removal = BackgroundRemovalService()
        self._compression = CompressionService()
        self._classification = ClassificationService()
        self._metadata_store = MetadataStore()

    @staticmethod
    def _flatten_on_white(image: Image.Image) -> Image.Image:
        """Vision models expect RGB -- a transparent cutout isn't valid classifier input."""
        flattened = Image.new("RGB", image.size, (255, 255, 255))
        flattened.paste(image, mask=image.split()[-1])
        return flattened

    def process(
        self,
        image: Union[Image.Image, str, Path],
        sku_id: Optional[str] = None,
        save_to_disk: bool = True,
    ) -> dict:
        """
        Run the full ingest pipeline on a single image.

        Args:
            image: PIL Image, or a path to an image file.
            sku_id: identifier used for the output filename and metadata
                record. If omitted and `image` is a path, the file stem is
                used; otherwise required.
            save_to_disk: if True, writes the compressed output to
                PROCESSED_DIR and the metadata record to METADATA_DIR.

        Returns:
            dict with keys:
                - sku_id: str
                - bytes: compressed output bytes
                - extension, mime_type: of the compressed output
                - output_path: Path, present only when save_to_disk=True
                - background_removal: status/provider info from
                    BackgroundRemovalService (the decoded image itself is
                    omitted here since its compressed form is already
                    returned as `bytes`)
                - compression: the raw dict from CompressionService.process
                - classification: the raw dict from ClassificationService.process
        """
        if isinstance(image, (str, Path)):
            path = Path(image)
            if sku_id is None:
                sku_id = path.stem
            pil_image = Image.open(path).convert("RGB")
        else:
            pil_image = image.convert("RGB") if image.mode != "RGB" else image

        if sku_id is None:
            raise ValueError("sku_id is required when passing a PIL Image directly")

        bg_result = self._bg_removal.process(pil_image)
        compression_result = self._compression.process(bg_result["image"])
        try:
            classification_result = self._classification.process(
                self._flatten_on_white(bg_result["image"])
            )
        except Exception as e:
            # Classification is enrichment, not the core artifact -- an
            # unavailable/misconfigured classifier (e.g. no API key yet)
            # shouldn't discard an image that was successfully processed.
            # Keys mirror ClassificationService.process()'s normal shape so
            # callers don't need a separate code path for this case.
            classification_result = {
                "attributes": {},
                "provider": None,
                "model": None,
                "status": "unavailable",
                "error": str(e),
            }
        bg_result_summary = {k: v for k, v in bg_result.items() if k != "image"}

        result = {
            "sku_id": sku_id,
            "bytes": compression_result["bytes"],
            "extension": compression_result["extension"],
            "mime_type": compression_result["mime_type"],
            "background_removal": bg_result_summary,
            "compression": compression_result,
            "classification": classification_result,
        }

        if save_to_disk:
            output_path = PROCESSED_DIR / f"{sku_id}{compression_result['extension']}"
            output_path.write_bytes(compression_result["bytes"])
            result["output_path"] = output_path

            self._metadata_store.save(sku_id, {
                "sku_id": sku_id,
                "attributes": classification_result["attributes"],
                "image_path": str(output_path),
                "extension": compression_result["extension"],
                "mime_type": compression_result["mime_type"],
                "background_removal": bg_result_summary,
                "compression": {k: v for k, v in compression_result.items() if k != "bytes"},
                "classification": {k: v for k, v in classification_result.items() if k != "attributes"},
                "ingested_at": datetime.now(timezone.utc).isoformat(),
            })

        return result
