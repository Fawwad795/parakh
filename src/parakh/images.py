"""Page loading and phone-photo style changes."""

import io
import random

from PIL import Image, ImageEnhance, ImageFilter, ImageOps

VARIANTS = ("original", "tilted", "dim_blur")


def load(data: bytes, max_side: int) -> Image.Image:
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    im.thumbnail((max_side, max_side), Image.LANCZOS)
    return im


def rotate(im: Image.Image, degrees: float) -> Image.Image:
    return im.rotate(degrees, expand=True, fillcolor=(255, 255, 255), resample=Image.BICUBIC)


def variant(im: Image.Image, name: str) -> Image.Image:
    if name == "original":
        return im
    if name == "tilted":
        return rotate(im, 4)
    if name == "dim_blur":
        return ImageEnhance.Brightness(im).enhance(0.6).filter(ImageFilter.GaussianBlur(1.2))
    raise ValueError(name)


def jitter(im: Image.Image, seed: int) -> Image.Image:
    """A slightly different copy per seed, so the volume test cannot reuse cached images."""
    r = random.Random(seed)
    return ImageEnhance.Brightness(rotate(im, r.uniform(-3, 3))).enhance(r.uniform(0.8, 1.1))


def to_jpeg(im: Image.Image) -> bytes:
    out = io.BytesIO()
    im.save(out, "JPEG", quality=90)
    return out.getvalue()
