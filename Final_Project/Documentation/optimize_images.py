"""Reproducibly resize original generated PNGs into responsive WebP assets."""
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageOps

PROJECT = Path(__file__).resolve().parents[1]
SOURCE = Path.home() / ".codex" / "generated_images" / "01a2610f-b1fe-7922-b7f8-a39c39e48481"
TARGET = PROJECT / "Website" / "assets" / "images" / "generated"
TARGET.mkdir(parents=True, exist_ok=True)
IMAGES = {
    "route-hoverla": "exec-2b2819d8-8969-4a0c-bb76-f18397f4faed.png",
    "route-borzhava": "exec-399bee33-4ba1-49f1-9e0d-cedc0052b79f.png",
    "route-synevyr": "exec-32f42370-a40a-45bf-9b8d-610ccbc72e5c.png",
    "route-shypit": "exec-eeb67a06-f08c-4019-946b-4b0079b6d5a1.png",
    "route-pip-ivan": "exec-7da1dca9-5279-472d-9817-0d58e9416368.png",
    "slider-hoverla": "exec-569e4fc6-472e-4afa-9506-c624401691a4.png",
    "slider-borzhava": "exec-f52da786-7e97-49b6-a52a-816824579073.png",
    "slider-synevyr": "exec-ca51d712-e27b-463a-a364-17b57268042c.png",
    "slider-shypit": "exec-38baee43-975e-43af-ab8f-1e1d5d4c52ec.png",
    "slider-pip-ivan": "exec-053fe8ac-085b-45a9-8f78-350c2b9e2a89.png",
    "gallery-sunrise": "exec-79209d0a-cc64-4f0e-9afb-aca73d35042e.png",
    "gallery-camp": "exec-f9723eb9-ebf2-43cc-b308-fba3fcdf4892.png",
    "gallery-forest": "exec-706eae79-339c-42de-8c40-69dd27a8c258.png",
}
manifest = {}
for name, filename in IMAGES.items():
    source = SOURCE / filename
    if not source.is_file(): raise FileNotFoundError(source)
    with Image.open(source) as original:
        image = ImageOps.exif_transpose(original).convert("RGB")
        assert image.width * 2 == image.height * 3, (name, image.size)
        paths = []
        for width in (640, 1200):
            resized = image.resize((width, width * 2 // 3), Image.Resampling.LANCZOS)
            out = TARGET / f"{name}-{width}.webp"
            resized.save(out, format="WEBP", quality=80, method=6)
            paths.append({"path": out.relative_to(PROJECT).as_posix(), "size_bytes": out.stat().st_size, "width": width, "height": width * 2 // 3})
    manifest[name] = {"original": filename, "sha256": hashlib.sha256(source.read_bytes()).hexdigest(), "outputs": paths}
(PROJECT / "Documentation" / "image_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Optimized {len(manifest)} unique images, {len(manifest) * 2} responsive WebP files")
