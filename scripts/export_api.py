#!/usr/bin/env python3
"""Export ComfyUI UI workflow JSON to API format (strip non-API nodes)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

SKIP_TYPES = {"Note", "MarkdownNote", "Reroute"}


def ui_to_api(ui_workflow: dict) -> dict:
    """Convert Save (API Format) style or raw nodes list to API prompt dict."""
    if "nodes" in ui_workflow:
        api = {}
        links = {lk[0]: lk for lk in ui_workflow.get("links", [])}
        for node in ui_workflow["nodes"]:
            ctype = node.get("type")
            if ctype in SKIP_TYPES:
                continue
            nid = str(node["id"])
            inputs = {}
            for inp in node.get("inputs", []):
                if inp.get("link") is not None:
                    link = links.get(inp["link"])
                    if link:
                        inputs[inp["name"]] = [str(link[1]), link[2]]
            for w in node.get("widgets_values", []):
                pass  # widget mapping is workflow-specific
            api[nid] = {"class_type": ctype, "inputs": inputs}
        return api
    return ui_workflow


def main() -> None:
    parser = argparse.ArgumentParser(description="Export UI workflow to API JSON")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with open(args.input, encoding="utf-8") as f:
        ui = json.load(f)
    api = ui_to_api(ui)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(api, f, indent=2)
    print(f"Wrote {len(api)} nodes → {args.output}")


if __name__ == "__main__":
    main()
