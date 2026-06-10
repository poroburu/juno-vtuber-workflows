# Stability Matrix — ComfyUI paths

| Item | Path |
|------|------|
| Install root | `%AppData%\Roaming\StabilityMatrix` |
| ComfyUI | `Packages\ComfyUI` |
| Models | `Models\StableDiffusion`, `Models\Lora` |
| User workflows | `Packages\ComfyUI\user\default\workflows` |

## Milestone 1 required nodes

Already present via Stability Matrix install:

- **Impact Pack** — inpaint, mask, segmentation
- **comfyui-videohelpersuite** — not used in Milestone 1

Install **only if needed**:

- `comfyui_controlnet_aux` — pose consistency for turnaround regeneration

## Deferred (do not install for Milestone 1)

- ComfyUI-Realtime-Lora / FluxTrainer
- ComfyUI_IPAdapter_plus
- WAN 2.2 production workflows
- MCP / Comfy Catapult

## API

Default host: `http://127.0.0.1:8188`

```powershell
python scripts/run_workflow.py --manifest manifests/05h-regional-inpaint.yaml --dry-run
```

Update `manifests/05h-regional-inpaint.yaml` checkpoint name to match your installed `novaAnimeXL` or Pony XL variant.
