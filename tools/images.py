"""Rebuild the browser assets from art/. Requires Pillow with WebP support."""

from pathlib import Path
from PIL import Image, ImageEnhance

root = Path(__file__).resolve().parents[1]
for name in ("night", "berry"):
    dest = root / "assets" / name
    dest.mkdir(parents=True, exist_ok=True)
    scene = Image.open(root / f"art/scene/{name}.png").convert("RGB")
    scene.save(dest / "scene.webp", quality=91, method=6)
    for file in sorted((root / "art" / name).glob("*.png")):
        with Image.open(file) as raw:
            side = raw.width
            pad = round(side * 0.024)
            img = raw.convert("RGBA").crop((pad, pad, side - pad, side - pad))
            img = ImageEnhance.Color(img).enhance(1.16)
            img.resize((288, 288), Image.Resampling.LANCZOS).save(
                dest / (file.stem + ".webp"), quality=91, method=5
            )
