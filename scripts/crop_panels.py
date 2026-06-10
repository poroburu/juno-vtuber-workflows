#!/usr/bin/env python3
"""Extract v0 layout crops and write provenance sidecars."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import yaml
from PIL import Image

def _default_character_root() -> Path:
    workflows_root = Path(__file__).resolve().parents[1]
    return workflows_root.parent / "juno-vtuber-characters" / "characters" / "juno-astraea"


DEFAULT_CHARACTER_ROOT = _default_character_root()


def frac_to_box(frac: list[float], size: tuple[int, int]) -> tuple[int, int, int, int]:
    w, h = size
    x0, y0, x1, y1 = frac
    return (int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h))


def triage_status(panel_key: str) -> tuple[str, list[str], list[str], list[str]]:
    """Return status, defects, allowed_use, forbidden_use for v0 crops."""
    turnaround = panel_key.startswith("turnaround_")
    if turnaround:
        return (
            "usable-with-mask",
            ["sock_height_inconsistent", "logo_geometry_approximate"],
            ["mask_reference", "placement_reference", "base_panel_seed"],
            ["lora_training", "final_sheet_direct", "symbol_reference"],
        )
    if panel_key.startswith("expression_") or panel_key.startswith("eyes_"):
        return (
            "usable-with-mask",
            ["v0_layout_only"],
            ["base_panel_seed", "placement_reference"],
            ["lora_training", "final_sheet_direct"],
        )
    if panel_key == "agent_governance_full_body":
        return (
            "usable-with-mask",
            ["hair_line_density_high", "logo_geometry_approximate"],
            ["base_panel_seed", "mask_reference"],
            ["lora_training", "final_sheet_direct"],
        )
    return (
        "usable-with-mask",
        ["v0_layout_only", "signal_ribbon_text_soft"],
        ["base_panel_seed", "placement_reference"],
        ["lora_training", "final_sheet_direct"],
    )


def panel_path_for_key(key: str) -> Path:
    if key.startswith("turnaround_"):
        view = key.replace("turnaround_", "")
        return Path("panels") / "turnaround" / view / "draft"
    if key.startswith("expression_"):
        name = key.replace("expression_", "")
        return Path("panels") / "expressions" / name / "draft"
    if key.startswith("eyes_"):
        name = key.replace("eyes_", "")
        return Path("panels") / "eyes" / name / "draft"
    if key == "agent_governance_full_body":
        return Path("panels") / "governance-mode" / "full-body" / "draft"
    if key.startswith("companion_"):
        name = key.replace("companion_", "")
        return Path("panels") / "companions" / name / "draft"
    if key == "outfit_details":
        return Path("panels") / "outfit-details" / "outfit_details" / "draft"
    if key == "accessories_tools":
        return Path("panels") / "accessories" / "accessories_tools" / "draft"
    return Path("panels") / key / "draft"


def main() -> None:
    parser = argparse.ArgumentParser(description="Crop v0 reference sheet into panel regions")
    parser.add_argument(
        "--character-root",
        type=Path,
        default=DEFAULT_CHARACTER_ROOT,
        help="Path to characters/juno-astraea",
    )
    args = parser.parse_args()
    root: Path = args.character_root
    design = root / "design"
    source_path = design / "v0-reference-sheet.png"
    regions_path = design / "crop_regions.yaml"

    if not source_path.exists():
        raise SystemExit(f"Missing v0 sheet: {source_path}")

    with open(regions_path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    image = Image.open(source_path).convert("RGBA")
    size = image.size
    crops_dir = root / "refs" / "crops"
    crops_dir.mkdir(parents=True, exist_ok=True)

    manifest = {"source": str(source_path.name), "size": list(size), "crops": []}

    for key, spec in cfg["regions"].items():
        box = frac_to_box(spec["frac"], size)
        crop = image.crop(box)
        crop_id = spec["panel_id"]
        crop_png = crops_dir / f"{crop_id}.png"
        crop.save(crop_png)

        status, defects, allowed, forbidden = triage_status(key)
        sidecar = {
            "crop_id": crop_id,
            "panel_key": key,
            "source": "v0-reference-sheet.png",
            "region_frac": spec["frac"],
            "region_px": list(box),
            "status": status,
            "defects": defects,
            "allowed_use": allowed,
            "forbidden_use": forbidden,
            "object_policy_block": spec.get("object_policy_block"),
            "reviewer": None,
            "reviewed_at": None,
        }
        sidecar_path = crops_dir / f"{crop_id}.yaml"
        with open(sidecar_path, "w", encoding="utf-8") as f:
            yaml.dump(sidecar, f, default_flow_style=False, sort_keys=False)

        panel_dir = root / panel_path_for_key(key)
        panel_dir.mkdir(parents=True, exist_ok=True)
        base_path = panel_dir / "base.png"
        crop.save(base_path)

        manifest["crops"].append({"crop_id": crop_id, "panel_key": key, "path": str(crop_png.relative_to(root))})

    manifest_path = crops_dir / "manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    print(f"Cropped {len(manifest['crops'])} regions from {size[0]}x{size[1]} -> {crops_dir}")


if __name__ == "__main__":
    main()
