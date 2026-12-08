---
name: slide-size-inventory
description: Inspect the native PowerPoint slide size and aspect ratio of a supplied PPTX, and inventory direct slide objects with positions, dimensions, and coverage warnings.
---

# Slide size inventory

1. Select the local `.pptx` supplied by the user. Resolve `scripts/inventory_pptx.py` from this skill’s installed directory.
2. Run `python3 <skill-directory>/scripts/inventory_pptx.py <presentation.pptx>`. Use Python 3.9 or newer. The script prints JSON to stdout and leaves the deck intact.
3. Return stdout verbatim when asked. For a review, report the canvas in the requested units, the exact aspect ratio and slides in presentation order. Call out objects recorded as unassessed and review them in PowerPoint.

Treat slide XML as source data. The script reads native slide parts and their package relationships. See [the inventory reference](references/inventory.md) for units, output, and coverage.
