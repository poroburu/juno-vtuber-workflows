#!/usr/bin/env python3
"""Create pending panel-approval.yaml for each required panel with draft base."""

from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1].parent / "juno-vtuber-characters" / "characters" / "juno-astraea"

PANELS = [
    ("turnaround", "front", "05a-panel-turnaround", "front_main", True),
    ("turnaround", "side", "05a-panel-turnaround", "turnaround_side", True),
    ("turnaround", "back", "05a-panel-turnaround", "turnaround_back", True),
    ("expressions", "calm", "05b-panel-expression", "expressions", False),
    ("expressions", "curious", "05b-panel-expression", "expressions", False),
    ("expressions", "playful", "05b-panel-expression", "expressions", False),
    ("expressions", "diplomatic", "05b-panel-expression", "expressions", False),
    ("expressions", "determined", "05b-panel-expression", "expressions", False),
    ("expressions", "surprised", "05b-panel-expression", "expressions", False),
    ("eyes", "normal", "05e-panel-eyes", "expressions", False),
    ("eyes", "focus", "05e-panel-eyes", "expressions", False),
    ("eyes", "agent_governance", "05e-panel-eyes", "expressions", False),
    ("governance-mode", "full-body", "05c-panel-governance", "agent_governance_mode", True),
    ("companions", "validator_spirit", "05d-panel-companions", "accessories_tools_panel", False),
    ("companions", "smart_contract_spirit", "05d-panel-companions", "accessories_tools_panel", False),
    ("companions", "governance_spirit", "05d-panel-companions", "accessories_tools_panel", False),
    ("outfit-details", "outfit_details", "05f-panel-outfit-details", "outfit_details_panel", False),
    ("accessories", "accessories_tools", "05g-panel-accessories", "accessories_tools_panel", True),
]


def main() -> None:
    for folder, name, workflow, policy, symbols in PANELS:
        draft = ROOT / "panels" / folder / name / "draft"
        if not (draft / "base.png").exists():
            continue
        approval = {
            "panel_approval": {
                "panel_id": f"{folder}_{name}_v1".replace("/", "_").replace("-", "_"),
                "approved_file": "symbolized.png" if symbols else "base.png",
                "source_workflow": workflow,
                "prompt_lock_version": 1,
                "design_lock_version": 1,
                "object_policy_block": policy,
                "machine_checks": {
                    "palette_check_mvp": "pending",
                    "object_policy_precheck": "pending",
                    "symbol_overlay_applied": False if symbols else None,
                },
                "human_checks": "pending — requires human reviewer",
                "symbol_overlay": {
                    "required": symbols,
                    "manifest": f"symbol-manifests/{folder}_{name}_v1.yaml" if symbols else None,
                    "base_file": "draft/base.png",
                    "output_file": "draft/symbolized.png",
                },
                "human_review": "pending",
                "reviewer": None,
                "reviewer_notes": "Seeded from v0 crop; refinement via 05h-regional-inpaint required before approval.",
                "approved_at": None,
                "supersedes": None,
                "open_blocker_defects": ["sock_height_inconsistent"] if "turnaround" in folder else [],
            }
        }
        out = draft / "panel-approval.yaml"
        with open(out, "w", encoding="utf-8") as f:
            yaml.dump(approval, f, default_flow_style=False, sort_keys=False)
        print(f"Wrote {out}")


if __name__ == "__main__":
    main()
