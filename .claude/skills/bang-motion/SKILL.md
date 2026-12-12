---
name: bang-motion
description: Make punchy, high-energy motion graphics ("bang" motion) — kinetic typography that slams in on the beat, impact shakes, flash frames, burst lines, pop-in counters, whip transitions and bouncy end cards — built as code-driven HTML animations and rendered frame-by-frame to MP4 or GIF. Use when the user asks for motion graphics, an animated reel/Short/story, kinetic text, an animated hook or intro/outro, a logo sting, an animated price or stat reveal, or says "bang", "punchy", "hype" or "make it move" — including CoreBath reels, offers and explainer hooks. Not for live-action editing or AI-generated video.
---

# Bang motion

Bang motion is short, loud and rhythmic: every important word or number **hits** — it arrives fast, overshoots, lands on a beat, and the frame reacts (shake, flash, burst). Calm between hits makes the hits feel bigger.

Animations are written as HTML where every frame is a pure function of time `t`, then rendered frame by frame, so the MP4 is exactly what you designed — no dropped frames, no timing drift.

## 1. Brief

- **Message:** the 1–4 words or numbers that must hit. Cut everything else; one idea per hit.
- **Format:** reel/story 1080×1920 (default), square 1080×1080, landscape 1920×1080. Length 3–15 s (a hook is 2–4 s, a full reel 8–15 s).
- **Track / tempo:** if the user has music, get its BPM (or ask). No track → design at 120 BPM and say so; the user can add licensed music in their editor or pass `--audio`.
- **Brand:** colours, font, logo (as SVG/PNG the user provides). For CoreBath, take colours from the repo's pages (`core-bath-quote/index.html`, `core-bath-visit/public/index.html`). Never imitate another brand's sting, logo or signature animation.

## 2. Plan the beat sheet first

Before code, write a beat sheet: one row per hit.

| Beat | Time | Hit (text/visual) | Entrance | Impact reaction | Exit |
|---|---|---|---|---|---|
| 0 | 0.00 | TILES | slam from 4× | shake + flash + burst | push up |
| 4 | 2.00 | aren't **waterproof** | whip from right | marker sweep | zoom out |

- At 120 BPM a beat = 0.5 s. Land impacts **on** beats; start entrances 0.2–0.3 s *before* the beat so the landing is on it.
- Alternate big and small hits; leave 1–2 calm beats before the biggest one.
- Hold each readable phrase ≥ 1.2 s (about 3 words per second of reading time).

## 3. Build from the template

Copy `templates/bang-template.html` into the project (default `motion/<slug>.html`) and edit it. It contains:

- An **engine**: easings (`outBack`, `outExpo`, `outElastic`…), `prog(t, start, dur, ease)`, seeded `shake()`, `flash()`, `burst()` — all deterministic.
- A **timeline** inside `window.seek(t)`: one block per scene computing transforms/opacity from `t`.
- `window.DURATION` in seconds, a `CONFIG.bpm`, and a browser preview loop (`?t=2.5` freezes a frame).

Rules:
- Everything visual must be derived from `t` inside `seek`. No `setTimeout`, no CSS `transition`, no `Math.random()` (use `rnd(n)`), no reliance on real time. CSS `@keyframes` are tolerated (the renderer scrubs them) but avoid mixing them with `seek`.
- Animate only `transform` and `opacity` where possible; they render fastest and cleanly.
- Fonts: local/system fonts or files bundled next to the HTML. CDNs may be unreachable when rendering; check the stills show the intended font.
- Keep text inside the safe area: on 9:16, nothing important in the top 250 px, bottom 400 px, or right 160 px (platform UI).
- Contrast: when a highlight sits behind text, flip the text to dark ink (the template shows how).

Effect recipes and timing guidance are in `references/motion-language.md`.

## 4. Check stills, then render

```bash
R=.claude/skills/bang-motion/scripts/render-video.js
node $R motion/clip.html --still 0.3          # PNG of one frame (check each impact moment)
node $R motion/clip.html motion/clip.mp4      # full MP4, 30 fps, 1080x1920
node $R motion/clip.html out.mp4 --fps 60 --width 1080 --height 1080
node $R motion/clip.html out.mp4 --audio track.mp3   # mux music (user-supplied, licensed)
node $R motion/clip.html out.gif --gif               # small preview GIF
```

The renderer (Playwright + ffmpeg) calls `seek(t)` for every frame, screenshots it and encodes H.264 (`yuv420p`, `+faststart`) which plays on Instagram, YouTube, WhatsApp. It reports page errors. About 4 s of render time per second of 1080×1920 video.

**Look before delivering:** render stills at each impact, mid-transition, and the final frame; open them with the Read tool (or stack them into one contact sheet with `ffmpeg -i a.png -i b.png -filter_complex hstack=2 sheet.png`). Check legibility, safe area, contrast, nothing clipped during overshoot/shake, the correct font. Fix and re-render.

## 5. Deliver

- Save the `.html` source and `.mp4` next to each other; send the MP4 (and a contact sheet of key frames) to the user.
- State the BPM it was timed to and the beat each hit lands on, so the user can line up their track.
- Offer variants cheaply: other aspect ratios (change stage size and positions), a no-text version, a 3 s hook cut, or a transparent overlay for compositing in an editor (set the page and stage backgrounds to `transparent`, then render `--frames dir --transparent` to get PNGs with alpha).

## Pairs well with

- **vox-explainer:** animate the hook, key numbers and takeaway of an explainer script.
- **claude-drawing:** draw SVG illustrations, icons or cutaways, then inline them and animate their groups.
