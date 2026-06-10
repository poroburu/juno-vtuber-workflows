# juno-vtuber-workflows

ComfyUI workflows and Python tooling for the Juno Astraea VTuber pipeline.

**Status:** Work in progress. Milestone 1 is an art-production scaffold for decomposing the v0 Juno Astraea sheet into approved panels; runtime, LoRA, MCP, Catapult, and WAN work are intentionally deferred.

**Character assets:** [juno-vtuber-characters](https://github.com/poroburu/juno-vtuber-characters) (`characters/juno-astraea/`).

## Milestone 1 scope

- `05h-regional-inpaint` — masked regional fixes
- `12-symbol-overlay` — deterministic SVG composite (`scripts/symbol_overlay.py`)
- `11-sheet-compose` — stitch approved panels (`scripts/sheet_compose.py`)
- Machine gates — `scripts/score_outputs.py`

**Not in scope until v1 sheet:** LoRA trainer, WAN, MCP, Comfy Catapult, runtime.

## Setup

```powershell
pip install -r requirements.txt
```

ComfyUI runs via Stability Matrix. See [docs/stability-matrix.md](docs/stability-matrix.md).

## Scripts

| Script | Purpose |
|--------|---------|
| `crop_panels.py` | Extract v0 layout crops + provenance sidecars |
| `symbol_overlay.py` | Apply Juno SVG marks from manifest |
| `sheet_compose.py` | Compose v1 sheet from approved panels |
| `score_outputs.py` | Machine checks only |
| `run_workflow.py` | Submit ComfyUI API workflow |
| `export_api.py` | Export UI workflow JSON to API format |

## Run regional inpaint

```powershell
python scripts/run_workflow.py --manifest manifests/05h-regional-inpaint.yaml
```
