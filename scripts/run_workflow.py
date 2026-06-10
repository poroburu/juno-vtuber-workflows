#!/usr/bin/env python3
"""Minimal ComfyUI /prompt runner for Milestone 1 (not Comfy Catapult)."""

from __future__ import annotations

import argparse
import json
import time
import uuid
from pathlib import Path

import requests
import yaml

ROOT = Path(__file__).resolve().parents[1]


def load_manifest(manifest_path: Path) -> dict:
    with open(manifest_path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_workflow(api_path: Path) -> dict:
    with open(api_path, encoding="utf-8") as f:
        return json.load(f)


def apply_params(workflow: dict, params: dict) -> dict:
    """Set widget values on nodes listed in manifest params map."""
    wf = json.loads(json.dumps(workflow))
    for node_id, values in params.items():
        if node_id in wf:
            inputs = wf[node_id].get("inputs", {})
            for k, v in values.items():
                inputs[k] = v
            wf[node_id]["inputs"] = inputs
    return wf


def queue_prompt(host: str, workflow: dict) -> str:
    client_id = str(uuid.uuid4())
    payload = {"prompt": workflow, "client_id": client_id}
    r = requests.post(f"{host}/prompt", json=payload, timeout=30)
    r.raise_for_status()
    return r.json()["prompt_id"]


def wait_history(host: str, prompt_id: str, timeout: float = 600) -> dict:
    start = time.time()
    while time.time() - start < timeout:
        r = requests.get(f"{host}/history/{prompt_id}", timeout=30)
        r.raise_for_status()
        data = r.json()
        if prompt_id in data:
            return data[prompt_id]
        time.sleep(1)
    raise TimeoutError(f"Prompt {prompt_id} did not complete within {timeout}s")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a ComfyUI API workflow from manifest")
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--host", default="http://127.0.0.1:8188")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    manifest = load_manifest(args.manifest)
    api_rel = manifest["workflow_api"]
    api_path = ROOT / api_rel
    workflow = load_workflow(api_path)
    if manifest.get("params"):
        workflow = apply_params(workflow, manifest["params"])

    if args.dry_run:
        print(json.dumps({"manifest": manifest["name"], "nodes": len(workflow)}, indent=2))
        return

    prompt_id = queue_prompt(args.host, workflow)
    print(f"Queued prompt_id={prompt_id}")
    history = wait_history(args.host, prompt_id)
    print(json.dumps(history.get("outputs", {}), indent=2))


if __name__ == "__main__":
    main()
