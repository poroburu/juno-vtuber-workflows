#!/usr/bin/env python3
"""Compose juno-astraea-v1.0.png from approved panel files."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import yaml
from PIL import Image, ImageDraw

DEFAULT_CHARACTER_ROOT = (
    Path(__file__).resolve().parents[1].parent / "juno-vtuber-characters" / "characters" / "juno-astraea"
)


def resolve_panel_path(root: Path, category: str, panel_name: str, draft: bool) -> Path | None:
    mapping = {
        ("turnaround", "front"): ("turnaround", "front"),
        ("turnaround", "side"): ("turnaround", "side"),
        ("turnaround", "back"): ("turnaround", "back"),
        ("expressions", "calm"): ("expressions", "calm"),
        ("expressions", "curious"): ("expressions", "curious"),
        ("expressions", "playful"): ("expressions", "playful"),
        ("expressions", "diplomatic"): ("expressions", "diplomatic"),
        ("expressions", "determined"): ("expressions", "determined"),
        ("expressions", "surprised"): ("expressions", "surprised"),
        ("eyes", "normal"): ("eyes", "normal"),
        ("eyes", "focus"): ("eyes", "focus"),
        ("eyes", "agent_governance"): ("eyes", "agent_governance"),
        ("mode", "agent_governance_full_body"): ("governance-mode", "full-body"),
        ("companions", "validator_spirit"): ("companions", "validator_spirit"),
        ("companions", "smart_contract_spirit"): ("companions", "smart_contract_spirit"),
        ("companions", "governance_spirit"): ("companions", "governance_spirit"),
        ("details", "outfit_details"): ("outfit-details", "outfit_details"),
        ("details", "accessories_tools"): ("accessories", "accessories_tools"),
    }
    folder, name = mapping.get((category, panel_name), (category, panel_name))
    sub = "draft" if draft else "approved"
    base = root / "panels" / folder / name / sub
    approval_path = base / "panel-approval.yaml"
    prefer_symbolized = True
    if approval_path.exists() and not draft:
        with open(approval_path, encoding="utf-8") as f:
            doc = yaml.safe_load(f)
        pa = doc.get("panel_approval", {})
        if pa.get("human_review") != "approved":
            return None
        prefer_symbolized = pa.get("approved_file", "symbolized.png") == "symbolized.png"
    order = ("symbolized.png", "base.png") if prefer_symbolized else ("base.png", "symbolized.png")
    for fname in order:
        p = base / fname
        if p.exists():
            return p
    return None


def check_approvals(root: Path) -> list[str]:
    missing = []
    with open(root / "milestone_1_required_panels.yaml", encoding="utf-8") as f:
        req = yaml.safe_load(f)["milestone_1_required_panels"]
    for category, names in req.items():
        for name in names:
            if resolve_panel_path(root, category, name, draft=False) is None:
                missing.append(f"{category}/{name}")
    return missing


def compose(root: Path, template_path: Path, output_path: Path, draft: bool = False) -> dict:
    with open(template_path, encoding="utf-8") as f:
        template = json.load(f)

    if not draft:
        missing_approvals = check_approvals(root)
        if missing_approvals:
            raise SystemExit(
                "Production compose blocked. Panels lacking human_review: approved\n"
                + "\n".join(f"  - {m}" for m in missing_approvals)
                + "\nUse --draft for preview from draft/ panels."
            )

    canvas = Image.new("RGB", (template["width"], template["height"]), template.get("background", "#FFFEF8"))
    draw = ImageDraw.Draw(canvas)
    report = {"placed": [], "missing": [], "draft_mode": draft}

    for slot in template["slots"]:
        cat = slot["category"]
        name = slot["name"]
        path = resolve_panel_path(root, cat, name, draft=draft)
        if path is None:
            report["missing"].append(f"{cat}/{name}")
            continue
        img = Image.open(path).convert("RGBA")
        box = slot["box"]
        tw, th = box[2] - box[0], box[3] - box[1]
        img.thumbnail((tw, th), Image.Resampling.LANCZOS)
        ox = box[0] + (tw - img.width) // 2
        oy = box[1] + (th - img.height) // 2
        canvas.paste(img, (ox, oy), img)
        report["placed"].append({"slot": slot["id"], "file": str(path.relative_to(root))})

    if draft:
        draw.text((40, 30), "DRAFT — pending human approval on all panels", fill="#270B0D")
        draw.text((40, 60), "JUNO ASTRAEA — juno-astraea-v1.0-draft", fill="#FF7B7C")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output_path)
    report["output"] = str(output_path)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Compose reference sheet from panel slots")
    parser.add_argument("--character-root", type=Path, default=DEFAULT_CHARACTER_ROOT)
    parser.add_argument("--template", type=Path, default=None)
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--draft", action="store_true", help="Use draft/ panels; watermark as DRAFT")
    args = parser.parse_args()
    root = args.character_root
    template = args.template or (root / "sheets" / "templates" / "juno-astraea-v1-template.json")
    output = args.output or (
        root / "sheets" / ("juno-astraea-v1.0-draft.png" if args.draft else "juno-astraea-v1.0.png")
    )
    report = compose(root, template, output, draft=args.draft)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
