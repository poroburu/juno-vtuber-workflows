# Decomposition strategy

> **Decompose, don't regenerate.**

## Pipeline

```text
lock design → crop and triage v0 → track defects per affected panel
→ repair only with masks (05h) → overlay Juno symbols (12)
→ approve final symbolized panels → compose v1 sheet → stop
```

## v0 role

`design/v0-reference-sheet.png` is **layout source only**, not visual truth.

## Panel workflow order

1. Refine `base.png`
2. Machine prechecks (`score_outputs.py`)
3. Measure symbols → `symbol-manifests/*.yaml`
4. `symbol_overlay.py` → `symbolized.png`
5. Machine checks on symbolized
6. Human review + `REFINEMENT_CHECKLIST.md`
7. `panel-approval.yaml` with `human_review: approved`

## LoRA / runtime

Deferred until `juno-astraea-v1.0.png` Milestone 1 sign-off. See `BACKLOG.md`.
