# Centered resize model

Supply the JSON from the slide-size inventory, a target width and height, `--unit in|cm|mm|emu`, and `--mode fit|fill`. Target dimensions accept plain positive decimals and round to the nearest whole EMU. Calculations use exact rational arithmetic after that conversion. Reported inches round to three decimals.

For source width `sw`, source height `sh`, and target dimensions `tw`, `th`, fit selects `min(tw/sw, th/sh)` and fill selects `max(tw/sw, th/sh)`. Both apply one scale `s` around the source canvas center. The translation is `dx = (tw - s*sw)/2` and `dy = (th - s*sh)/2`. A source box `(x, y, w, h)` becomes `(s*x+dx, s*y+dy, s*w, s*h)`. The report lists any box extending strictly beyond a target edge, including boxes fully outside. The source-status column identifies records already crossing the original canvas.

Use the report as a geometric check. Review inherited positions, rotated or grouped objects, stroke thickness, shadows, text reflow, slide masters, and any unassessed content in the actual resized deck. Microsoft PowerPoint offers its own sizing and scaling options in Design → Slide Size. [Microsoft slide size guide](https://support.microsoft.com/en-us/powerpoint/change-the-size-of-your-powerpoint-slides)
