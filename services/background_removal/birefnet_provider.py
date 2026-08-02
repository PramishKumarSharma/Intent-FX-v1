"""
BiRefNet background removal provider.
Uses Hugging Face Transformers to load the BiRefNet model for high-quality
dichotomous image segmentation.
"""

import numpy as np
from PIL import Image

from services.background_removal.base_provider import BackgroundRemovalProvider


class BiRefNetProvider(BackgroundRemovalProvider):
    """Background removal using BiRefNet (Bilateral Reference Network)."""

    def __init__(self):
        self._model = None
        self._device = None

    @property
    def name(self) -> str:
        return "BiRefNet"

    def _load_model(self):
        """Lazy-load the BiRefNet model on first use."""
        if self._model is not None:
            return

        import torch
        from transformers import AutoModelForImageSegmentation

        from config import BIREFNET_MODEL_ID

        self._device = "cuda" if torch.cuda.is_available() else "cpu"
        self._model = AutoModelForImageSegmentation.from_pretrained(
            BIREFNET_MODEL_ID,
            trust_remote_code=True,
        )
        # Some of this checkpoint's layers load in fp16 regardless of device;
        # force fp32 so they match the fp32 input tensor from ToTensor().
        self._model = self._model.float()
        self._model.to(self._device)
        self._model.eval()

    def remove_background(self, image: Image.Image) -> Image.Image:
        """
        Remove background using BiRefNet model.

        Args:
            image: Input PIL Image (RGB).

        Returns:
            PIL Image with transparent background (RGBA).
        """
        import torch
        from torchvision import transforms

        self._load_model()

        original_size = image.size  # (width, height)

        # Preprocessing: resize to 1024x1024 and normalize
        transform = transforms.Compose([
            transforms.Resize((1024, 1024)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225],
            ),
        ])

        input_tensor = transform(image).unsqueeze(0).to(self._device)

        # Run inference
        with torch.no_grad():
            preds = self._model(input_tensor)[-1].sigmoid()

        # Post-process: convert prediction to mask
        pred = preds[0].squeeze()
        pred_np = pred.cpu().numpy()

        # Normalize to 0-255
        pred_np = (pred_np - pred_np.min()) / (pred_np.max() - pred_np.min() + 1e-8)
        mask = (pred_np * 255).astype(np.uint8)

        # Resize mask back to original image size
        mask_image = Image.fromarray(mask).resize(original_size, Image.BILINEAR)

        # Apply mask as alpha channel
        result = image.convert("RGBA")
        result.putalpha(mask_image)

        return result
