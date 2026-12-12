# Styles, palettes and snippets

## Styles

| Style | Look | How |
|---|---|---|
| **Flat illustration** | Solid fills, no outlines or one dark outline, 1–2 shade steps for depth, soft shadows. | Base fill + one darker shade for the shadow side; shadows as 10–15 % black ellipses. |
| **Line art / icon** | Single stroke weight, no fills (or one accent fill), round caps. | 24-unit grid for icons, 2 px stroke, 2 px padding; scale up with `viewBox`. |
| **Hand-drawn sketch** | Wobbly ink lines, hatched shading, paper texture, marker highlight. | `#rough` filter below on strokes, hatch pattern for shading, paper background. |
| **Technical diagram / plan** | Thin precise lines, dimension lines, labels, hatching for cut materials. | 1 SVG unit = 1 mm (or 10 mm) scale; see `bathroom-drawing.md`. |
| **Paper cut-out** | Layered flat shapes with drop shadows and slight rotation. | `#shadow` filter, rotate groups ±1–3°. |
| **Isometric** | 30° projection, three visible faces with three tones. | Build on an isometric grid: x-axis at 30°, y-axis at 150°, z vertical; top face lightest, left mid, right darkest. |

## Default palettes (swap for brand colours)

- **Warm neutral (interiors):** `#F4F1EA` paper, `#E9E4DA` wall, `#C9BBA6` wood/stone, `#2F2A26` ink, accent `#C8733F` terracotta.
- **Cool clean (bathrooms, water):** `#F7F9FA` white, `#DCE6EA` tile, `#8FB3C4` water, `#2C3E4A` ink, accent `#E7B94C` brass.
- **Explainer (high contrast):** `#F4F1EA` paper, `#1A1A1A` ink, `#FFD23F` highlight, `#3D6B8C` secondary, `#9A9A9A` muted.
- **Dark premium:** `#121212` background, `#1E1E1E` surface, `#EDEDED` text, accent `#C9A86A` gold.

Keep to one accent; use it only on the thing that matters.

## Snippets

Hand-drawn wobble filter (apply to strokes/outlines):
```svg
<filter id="rough" x="-5%" y="-5%" width="110%" height="110%">
  <feTurbulence type="fractalNoise" baseFrequency="0.03" numOctaves="2" seed="3"/>
  <feDisplacementMap in="SourceGraphic" scale="3"/>
</filter>
```

Paper texture background:
```svg
<filter id="paper"><feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="3" stitchTiles="stitch"/>
  <feColorMatrix values="0 0 0 0 0.45  0 0 0 0 0.40  0 0 0 0 0.35  0 0 0 0.06 0"/></filter>
<rect width="100%" height="100%" fill="#F4F1EA"/><rect width="100%" height="100%" filter="url(#paper)"/>
```

Hatching for shading or cut material:
```svg
<pattern id="hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
  <line x1="0" y1="0" x2="0" y2="8" stroke="#2F2A26" stroke-width="1.2"/></pattern>
```

Tile grid:
```svg
<pattern id="tiles" width="60" height="60" patternUnits="userSpaceOnUse">
  <rect width="60" height="60" fill="#DCE6EA"/><path d="M60 0H0V60" fill="none" stroke="#FFFFFF" stroke-width="2"/></pattern>
```

Soft drop shadow:
```svg
<filter id="shadow" x="-10%" y="-10%" width="130%" height="130%">
  <feDropShadow dx="0" dy="6" stdDeviation="6" flood-color="#000" flood-opacity="0.18"/></filter>
```

Arrowhead marker:
```svg
<marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
  <path d="M0 0L10 5L0 10z" fill="#1A1A1A"/></marker>
<!-- use: <path d="…" marker-end="url(#arrow)"/> -->
```

Marker highlight behind text:
```svg
<rect x="…" y="…" width="…" height="…" fill="#FFD23F" opacity="0.8" transform="skewX(-8)" rx="3"/>
```
