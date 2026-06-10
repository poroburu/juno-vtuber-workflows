#!/usr/bin/env python3
"""Deterministic Juno symbol overlay — no diffusion."""

from __future__ import annotations

import argparse
from io import BytesIO
from pathlib import Path

import yaml
from PIL import Image, ImageDraw

try:
    import cairosvg

    HAS_CAIRO = True
except (ImportError, OSError):
    cairosvg = None  # type: ignore
    HAS_CAIRO = False

DEFAULT_CHARACTER_ROOT = (
    Path(__file__).resolve().parents[1].parent / "juno-vtuber-characters" / "characters" / "juno-astraea"
)


def rasterize_svg_cairo(svg_path: Path, width: int, height: int) -> Image.Image:
    png_bytes = cairosvg.svg2png(url=str(svg_path), output_width=width, output_height=height)
    return Image.open(BytesIO(png_bytes)).convert("RGBA")


def rasterize_juno_mark(variant: str, width: int, height: int) -> Image.Image:
    """Pillow fallback when cairo is unavailable (Windows)."""
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    salmon = (255, 123, 124, 255)
    white = (255, 255, 255, 255)
    if variant == "enclosed":
        draw.ellipse([1, 1, width - 2, height - 2], fill=salmon)
        color = white
    else:
        color = salmon
    cx = width // 2
    stem_w = max(2, width // 8)
    draw.rectangle([cx - stem_w // 2, height // 6, cx + stem_w // 2 - 1, height * 2 // 3], fill=color)
    bar_h = max(2, height // 12)
    draw.rectangle([width // 4, height // 2, width * 3 // 4, height // 2 + bar_h], fill=color)
    arm_len = width // 3
    arm_w = max(2, width // 14)
    for angle in (45, -45, 70, -70):
        import math

        rad = math.radians(angle)
        x2 = cx + int(arm_len * math.cos(rad))
        y2 = height // 3 + int(arm_len * math.sin(rad))
        draw.line([cx, height // 3, x2, y2], fill=color, width=arm_w)
    return img


def load_mark(svg_path: Path, variant: str, width: int, height: int) -> Image.Image:
    png_path = svg_path.with_suffix(".png")
    if png_path.exists():
        mark = Image.open(png_path).convert("RGBA")
        return mark.resize((width, height), Image.Resampling.LANCZOS)
    if HAS_CAIRO and svg_path.exists():
        return rasterize_svg_cairo(svg_path, width, height)
    return rasterize_juno_mark(variant, width, height)


def apply_manifest(manifest_path: Path, character_root: Path) -> Path:
    with open(manifest_path, encoding="utf-8") as f:
        manifest = yaml.safe_load(f)

    input_path = character_root / manifest["input"]
    output_path = character_root / manifest["output"]
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if not input_path.exists():
        raise FileNotFoundError(f"Input panel not found: {input_path}")

    base = Image.open(input_path).convert("RGBA")
    for sym in manifest.get("symbols", []):
        svg_path = character_root / sym["svg"]
        w = int(sym["width"])
        h = int(sym.get("height", sym["width"]))
        variant = sym.get("variant", "enclosed")
        mark = load_mark(svg_path, variant, w, h)
        if sym.get("rotation_deg"):
            mark = mark.rotate(-float(sym["rotation_deg"]), expand=True, resample=Image.Resampling.BICUBIC)
        opacity = float(sym.get("opacity", 1.0))
        if opacity < 1.0:
            alpha = mark.split()[3]
            alpha = alpha.point(lambda p: int(p * opacity))
            mark.putalpha(alpha)
        base.paste(mark, (int(sym["x"]), int(sym["y"])), mark)

    base.save(output_path)
    print(f"Wrote {output_path}")
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Apply deterministic Juno SVG overlays")
    parser.add_argument("manifest", type=Path, help="Symbol manifest YAML path")
    parser.add_argument("--character-root", type=Path, default=DEFAULT_CHARACTER_ROOT)
    args = parser.parse_args()
    apply_manifest(args.manifest, args.character_root)


if __name__ == "__main__":
    main()
