#!/usr/bin/env python3
"""Machine checks only — never claims human_checks pass."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import yaml
from PIL import Image

DEFAULT_CHARACTER_ROOT = (
    Path(__file__).resolve().parents[1].parent / "juno-vtuber-characters" / "characters" / "juno-astraea"
)


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore


def rgb_distance(a: tuple[int, int, int], b: tuple[int, int, int]) -> float:
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def sample_corners(image: Image.Image) -> list[tuple[int, int, int]]:
    w, h = image.size
    points = [(2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3)]
    rgb = image.convert("RGB")
    return [rgb.getpixel(p) for p in points]


def palette_check_mvp(image_path: Path, palette_path: Path, threshold: float = 30.0) -> dict:
    with open(palette_path, encoding="utf-8") as f:
        palette = yaml.safe_load(f)
    cream = hex_to_rgb(palette["official"]["cream"]["hex"])
    image = Image.open(image_path)
    samples = sample_corners(image)
    distances = [rgb_distance(s, cream) for s in samples]
    avg = sum(distances) / len(distances)
    return {
        "check": "palette_check_mvp",
        "pass": avg <= threshold * 2,
        "avg_rgb_distance_to_cream": round(avg, 2),
        "threshold_note": "corner samples vs cream; rough MVP",
    }


def object_policy_precheck(panel_manifest: dict, gates_path: Path) -> dict:
    with open(gates_path, encoding="utf-8") as f:
        gates = yaml.safe_load(f)
    machine = gates["object_policy_precheck"]["machine"]
    checks = {}
    ok = True
    if "expected_panel_type_matches_manifest" in str(machine):
        checks["panel_type_declared"] = bool(panel_manifest.get("object_policy_block"))
        ok = ok and checks["panel_type_declared"]
    if panel_manifest.get("symbol_overlay_required") and panel_manifest.get("symbol_manifest"):
        checks["symbol_manifest_present"] = Path(panel_manifest["symbol_manifest"]).exists()
        ok = ok and checks["symbol_manifest_present"]
    else:
        checks["symbol_manifest_present"] = True
    checks["label_text_manual_only"] = True
    return {"check": "object_policy_precheck", "pass": ok, "details": checks}


def run_panel_checks(
    image_path: Path,
    panel_manifest: dict,
    character_root: Path,
) -> dict:
    palette_path = character_root / "brand" / "palette.yaml"
    gates_path = character_root / "visual-readability-gate.yaml"
    results = {
        "image": str(image_path),
        "machine_checks": [
            palette_check_mvp(image_path, palette_path),
            object_policy_precheck(panel_manifest, gates_path),
        ],
        "human_checks": "NOT_RUN — requires human reviewer",
    }
    results["all_machine_pass"] = all(c["pass"] for c in results["machine_checks"])
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Run machine quality gates on a panel image")
    parser.add_argument("image", type=Path)
    parser.add_argument("--panel-id", required=True)
    parser.add_argument("--object-policy-block", required=True)
    parser.add_argument("--symbol-overlay-required", action="store_true")
    parser.add_argument("--symbol-manifest", type=Path, default=None)
    parser.add_argument("--character-root", type=Path, default=DEFAULT_CHARACTER_ROOT)
    parser.add_argument("--output-json", type=Path, default=None)
    args = parser.parse_args()

    manifest = {
        "panel_id": args.panel_id,
        "object_policy_block": args.object_policy_block,
        "symbol_overlay_required": args.symbol_overlay_required,
        "symbol_manifest": str(args.symbol_manifest) if args.symbol_manifest else None,
    }
    results = run_panel_checks(args.image, manifest, args.character_root)
    text = json.dumps(results, indent=2)
    print(text)
    if args.output_json:
        args.output_json.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
