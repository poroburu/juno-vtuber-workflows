#!/usr/bin/env python3
"""Run machine prechecks and symbol overlay for a panel (Milestone 1 helper)."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CHAR = ROOT.parent / "juno-vtuber-characters" / "characters" / "juno-astraea"


def main() -> None:
    parser = argparse.ArgumentParser(description="Panel refinement: precheck + symbol overlay")
    parser.add_argument("--panel-folder", type=Path, required=True, help="e.g. panels/turnaround/front/draft")
    parser.add_argument("--panel-id", required=True)
    parser.add_argument("--object-policy-block", required=True)
    parser.add_argument("--symbol-manifest", type=Path, default=None)
    args = parser.parse_args()

    folder = CHAR / args.panel_folder
    base = folder / "base.png"
    if not base.exists():
        raise SystemExit(f"Missing {base}")

    py = sys.executable
    score_args = [
        py,
        str(ROOT / "scripts" / "score_outputs.py"),
        str(base),
        "--panel-id",
        args.panel_id,
        "--object-policy-block",
        args.object_policy_block,
    ]
    if args.symbol_manifest:
        score_args.extend(["--symbol-overlay-required", "--symbol-manifest", str(args.symbol_manifest)])
    subprocess.run(score_args, check=True)

    if args.symbol_manifest:
        subprocess.run([py, str(ROOT / "scripts" / "symbol_overlay.py"), str(args.symbol_manifest)], check=True)
        print(json.dumps({"symbolized": str(folder / "symbolized.png")}))


if __name__ == "__main__":
    main()
