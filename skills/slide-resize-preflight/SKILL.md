---
name: slide-resize-preflight
description: Preflight a proposed PowerPoint slide size change from a slide-size inventory, project direct object boxes and identify likely clipping under centered fit or fill.
---

# Slide resize preflight

1. Select the local slide-size inventory JSON and identify the target canvas width, height, unit, and model. Get the target dimensions from the user or media specifications. If the user supplies only an aspect ratio, ask for a physical size or an accepted preset. When no model was selected, run both fit and fill and label each report.
2. Resolve `scripts/check_resize.py` from this skill’s installed directory and run `python3 <skill-directory>/scripts/check_resize.py <inventory.json> --width <width> --height <height> --unit <unit> --mode <mode>`. Units are `in`, `cm`, `mm` and `emu`. Models are `fit` and `fill`.
3. Return stdout verbatim when asked. For a review, prioritize newly crossing boxes and unassessed objects. Confirm the result in PowerPoint on a copy of the deck before using the target format.

The local report models axis-aligned boxes using uniform scaling and centering. See [the resize model](references/resize-model.md) for formulas and coverage.
