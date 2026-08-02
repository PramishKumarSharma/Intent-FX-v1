"""
Product-onto-background compositing.
Pure Pillow -- no ML involved. Resizes the product cutout to fit the
background, positions it, and drops a soft shadow beneath it for basic
realism.
"""

from PIL import Image, ImageDraw, ImageFilter


class CompositingService:
    """Composites an RGBA product cutout onto a background scene."""

    _PRODUCT_HEIGHT_RATIO = 0.7
    _SHADOW_BLUR_RADIUS = 20
    _SHADOW_OPACITY = 90

    def _resize_product(self, product: Image.Image, background: Image.Image) -> Image.Image:
        target_height = round(background.height * self._PRODUCT_HEIGHT_RATIO)
        scale = target_height / product.height
        target_width = round(product.width * scale)
        return product.resize((target_width, target_height), Image.LANCZOS)

    def _shadow_layer(self, size: tuple, product: Image.Image, position: tuple) -> Image.Image:
        shadow = Image.new("RGBA", size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(shadow)
        ellipse_width = round(product.width * 0.7)
        ellipse_height = round(product.height * 0.12)
        cx = position[0] + product.width // 2
        cy = position[1] + product.height
        draw.ellipse(
            [
                cx - ellipse_width // 2,
                cy - ellipse_height // 2,
                cx + ellipse_width // 2,
                cy + ellipse_height // 2,
            ],
            fill=(0, 0, 0, self._SHADOW_OPACITY),
        )
        return shadow.filter(ImageFilter.GaussianBlur(self._SHADOW_BLUR_RADIUS))

    def composite(
        self,
        product: Image.Image,
        background: Image.Image,
        anchor: str = "center",
    ) -> Image.Image:
        """
        Paste a product cutout onto a background scene with a soft shadow.

        Args:
            product: RGBA product cutout (transparent background).
            background: RGB (or RGBA) background scene.
            anchor: "center" or "bottom" -- vertical placement of the product.

        Returns:
            RGB composited image, sized to match `background`.
        """
        canvas = background.convert("RGBA").copy()
        product = self._resize_product(product.convert("RGBA"), canvas)

        x = (canvas.width - product.width) // 2
        y = canvas.height - product.height if anchor == "bottom" else (canvas.height - product.height) // 2

        shadow = self._shadow_layer(canvas.size, product, (x, y))
        canvas = Image.alpha_composite(canvas, shadow)
        canvas.paste(product, (x, y), mask=product.split()[-1])

        return canvas.convert("RGB")
