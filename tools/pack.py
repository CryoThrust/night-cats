"""Build a starter ZIP with an explicit file list and no playable solution."""

from pathlib import Path
import sys
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1]
out = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "dist"
out.mkdir(parents=True, exist_ok=True)
poses = "sleep awake left right glasses mask stripe hidden tongue bow paw yawn".split()
files = [
    "LICENSE",
    "levels.js",
    "learn.html",
    "docs/first.jpg",
    "docs/gameplay.jpg",
    "docs/atlas.jpg",
    "docs/01-ai.md",
    "docs/02-assets.md",
    "docs/03-levels.md",
]
for theme in ("night", "berry"):
    files.append(f"assets/{theme}/scene.webp")
    files.extend(f"assets/{theme}/{pose}-{i}.webp" for pose in poses for i in range(3))
archive = out / "night-cats-starter.zip"
with ZipFile(archive, "w", ZIP_DEFLATED) as z:
    z.write(root / "tools/START.txt", "night-cats-starter/START.txt")
    for file in files:
        z.write(root / file, f"night-cats-starter/{file}")
print(archive)
