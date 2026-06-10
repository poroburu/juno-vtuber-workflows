# BACKLOG — after Milestone 1

Items explicitly deferred per agent execution constraints.

## golden-set-lora

- Curate `refs/golden-set/` from **approved** panels only
- Install LoRA trainer in Stability Matrix
- Train `juno-astraea-v1` identity LoRA per `DESIGN_LOCK.md` lora policy
- Workflow: `03-lora-train`

## live2d-prep

- `08-part-separation` workflow
- Manual PSD material separation
- Live2D Cubism export to `live2d/model/`

## deferred-runtime

- Scaffold `juno-vtuber-runtime` repo
- Fork Open-LLM-VTuber
- Wire persona, expression map, ComfyUI reactive stills
- OBS WebSocket scenes
- JunoClaw `TaskAdapter` stubs
- WAN promo clips (`10-short-clips`)
- MCP production harness + Comfy Catapult

Trigger: human sign-off on `juno-astraea-v1.0.png` and completed Live2D prep.
