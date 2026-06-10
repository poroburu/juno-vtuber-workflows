# 05h-regional-inpaint (UI)

Build this workflow in ComfyUI canvas, then export:

```powershell
python scripts/export_api.py workflows/ui/05h-regional-inpaint.json workflows/api/05h-regional-inpaint.json
```

API template already exists at `workflows/api/05h-regional-inpaint.json` for headless runs.

Required nodes: LoadImage, mask, CheckpointLoaderSimple, VAEEncodeForInpaint, KSampler, VAEDecode, SaveImage.

Rules: tight mask, denoise ≤ 0.55, never full sheet.
