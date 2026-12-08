# Synthetic dispatch checklist

[The widescreen deck](widescreen-brief.pptx) is an original synthetic PowerPoint fixture. Its one 16:9 slide has a title, a checklist card, checklist text, and a handoff note near the left edge. Source canvas dimensions are 12,192,000 × 6,858,000 EMU, about 13.333 × 7.5 inches.

```sh
python3 skills/slide-size-inventory/scripts/inventory_pptx.py examples/widescreen-brief.pptx > slide-inventory.json
python3 skills/slide-resize-preflight/scripts/check_resize.py slide-inventory.json --width 10 --height 7.5 --unit in --mode fill
```

Compare the [inventory](widescreen-inventory.json) and [fill report](resize-preflight.md). The target is 10 × 7.5 inches (4:3). Centered fill puts the Handoff note 0.917 inches outside the left edge. Run the same command with `--mode fit` to see the [fit report](resize-fit.md), where all four direct object boxes are within the target.
