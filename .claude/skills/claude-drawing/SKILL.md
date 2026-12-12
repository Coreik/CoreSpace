---
name: claude-drawing
description: Draw pictures by writing SVG code — illustrations, icons, diagrams, floor plans, cutaways, infographics, storyboard frames, social graphics and hand-drawn-style sketches — then render to PNG, look at the result and refine it. Use when the user asks Claude to draw, sketch, illustrate, diagram or design a graphic or image, wants an icon or simple illustration, or needs a visual for an explainer, carousel, quote or website — including CoreBath bathroom layouts, plumbing/waterproofing cross-sections, fixture illustrations and before/after graphics. Not for photorealistic images (suggest an image generator) or for data charts (use the dataviz skill).
---

# Claude drawing

Claude draws by writing vector code. The drawing is the SVG file; the PNG is a preview to check it and to share. Every drawing goes through a **draw → render → look → fix** loop: never hand over a drawing you have not rendered and looked at.

## 1. Brief

Infer what you can; ask only if the subject itself is unclear.

- **Subject and purpose:** what it shows and where it will be used (Instagram post 1080×1080, reel/story frame 1080×1920, website hero 1600×900, A4 print 2480×3508 at 300 dpi, icon 512×512, explainer frame 1920×1080).
- **Style:** pick one and keep it consistent (see `references/styles.md`): *flat illustration*, *line art / icon*, *hand-drawn sketch*, *technical diagram / plan*, *paper cut-out*, *isometric*.
- **Palette:** use the brand's colours if known; else a 4–5 colour palette from `references/styles.md`. For CoreBath, read colours from the repo's pages (`core-bath-quote/index.html`, `core-bath-visit/public/index.html`) so graphics match the site.
- **Text in the image:** exact wording, language and font.

## 2. Plan before drawing

Write a short plan (in your head or a comment at the top of the SVG):
- Canvas size and `viewBox`, margins (≥ 5 % on each side; for social posts keep text out of the outer 10 %).
- Composition: focal point, rough positions of the main shapes on a grid (thirds or a 12-column grid), reading order.
- Layer order back to front: background → large shapes → details → outlines → labels.

## 3. Draw (SVG rules that keep drawings clean)

- Start with `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 W H" width="W" height="H">`. Work in whole numbers in the viewBox coordinate system.
- Group parts with `<g id="…">` named for what they are (`id="basin"`, `id="shower-glass"`); use `transform="translate(x,y)"` to place a group so its internal coordinates stay simple.
- Define colours once: CSS in `<style>` with classes (`.wall{fill:#E9E4DA}`), or `<defs>` for gradients, patterns (tile grids, hatching), markers (arrowheads) and reusable `<symbol>`s (a tile, a tap, a person). Reuse with `<use>`.
- Prefer simple primitives (`rect`, `circle`, `ellipse`, `line`, `polyline`) and build curves with `path` using `Q`/`C` commands; keep paths short and readable.
- CSS beats attributes: a class rule like `.ink{fill:none}` overrides `fill="#…"` on the same element. Keep stroke classes free of `fill`, or set fills via classes too.
- Strokes: consistent widths across the drawing (e.g. 2 / 4 / 6 px), `stroke-linecap="round"` and `stroke-linejoin="round"` for friendly styles; `vector-effect="non-scaling-stroke"` when groups are scaled.
- Text: `font-family` with safe fallbacks (`'Inter', 'Helvetica Neue', Arial, sans-serif`). If a web font is needed, `@import` it from Google Fonts in `<style>`; the PNG will show it, but an SVG opened offline falls back to the next font, so check the fallback looks acceptable too. Use `text-anchor="middle"` and `dominant-baseline="middle"` for centred labels. No text smaller than 14 px at final size (24 px for social).
- Hand-drawn feel: an `feTurbulence` + `feDisplacementMap` filter (scale 2–4) on outlines, slightly uneven line ends, and a paper texture; see `references/styles.md`.
- No external images unless the user provides them; no embedded raster tracing of copyrighted art. Draw original artwork — don't reproduce logos, characters or artwork owned by others.

For bathroom plans, cutaways and fixtures, follow the conventions in `references/bathroom-drawing.md` (scale, standard dimensions, symbols, layer stacks).

## 4. Render and look

```bash
node .claude/skills/claude-drawing/scripts/render.js path/to/drawing.svg            # → drawing.png at 2×
node .claude/skills/claude-drawing/scripts/render.js drawing.svg out.png --scale 1  # quick check
```

The script reads the size from the SVG, renders with headless Chromium (Playwright), and reports console/parse errors. Then **open the PNG with the Read tool and actually look at it.** Check:

- Nothing is clipped at the edges; margins are even.
- The focal point reads first; at thumbnail size (imagine it 200 px wide) the subject is still recognisable.
- Proportions look right (people ~1.7 m, door 2.1 m, WC ~0.7 m deep, etc.); perspective/isometric angles are consistent.
- Text is legible, spelled correctly, not overlapping shapes; contrast is strong (≥ 4.5 : 1 for body text).
- Colours stay within the palette; stroke widths are consistent.
- No stray shapes, gaps between parts that should touch, or z-order mistakes.

Fix and re-render. Two or three passes is normal. If Playwright is unavailable, validate with `xmllint --noout file.svg` and tell the user you couldn't preview it.

## 5. Deliver

- Save into the project (default `drawings/<slug>.svg` + `.png`) unless the user named a place.
- Send the PNG to the user so they can see it; mention the SVG is the editable source (opens in Figma, Illustrator, Inkscape, Canva via upload, or any browser).
- For several sizes (post + story + web), keep one master SVG and make variants by changing the `viewBox`/layout, not by redrawing.
- For a set (icons, carousel frames), share a contact sheet: an HTML page laying the PNGs out in a grid, rendered with the same script.
- Briefly note anything you approximated (e.g. "fixture dimensions are typical, not from the product spec").

## Pairs well with

- **vox-explainer:** draw the cutaways, maps and diagram frames listed in an explainer storyboard.
- **dataviz:** for charts with real data, follow that skill instead of drawing bars by hand.
