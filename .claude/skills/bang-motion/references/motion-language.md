# Bang motion language

## Timing

| Move | Duration | Easing |
|---|---|---|
| Slam in (scale 3–4× → 1) | 0.2–0.3 s | `inCubic` (accelerate into the impact) |
| Pop in (0 → 1 with overshoot) | 0.25–0.4 s | `outBack` (overshoot 1.7–2.5) |
| Whip in (off-screen → place) | 0.25–0.35 s | `outBack` or `outExpo`, add skew 15–25° that settles to 0 |
| Counter roll | 0.8–1.5 s | `outExpo` (fast, then crawls to the final number) |
| Bounce / jelly settle | 0.3–0.6 s | `outElastic` or damped sine squash-stretch |
| Exit | 0.12–0.2 s | `inCubic` — exits are faster than entrances |
| Impact shake | 0.2–0.35 s, amplitude 15–40 px | quadratic decay, seeded noise, ±1° rotation |
| Flash frame | 0.08–0.12 s | white overlay 0.6–0.9 → 0 |

At 30 fps one frame is 33 ms; nothing that must be seen should be shorter than 3 frames.

Beat maths: `beat = 60 / BPM`. 100 BPM = 0.6 s, 120 = 0.5 s, 128 = 0.469 s. Land impacts on beats, put small accents on half-beats.

## Effect recipes (all in the template engine)

- **Slam + impact:** scale from 4 → 1 with `inCubic`; at landing: `shake()`, `flash()`, `burst()`, plus squash-stretch `scale(1+a, 1-a)` with `a = 0.12·sin(40·dt)·e^(−10·dt)`.
- **Marker sweep:** a coloured block behind a word, `transform-origin: left`, `scaleX` 0 → 1 with `outCubic`; flip text to dark ink when it passes 50 %.
- **Counter:** `Math.round(lerp(0, N, prog(..., outExpo)))`, `font-variant-numeric: tabular-nums` so digits don't jitter; pop scale on landing.
- **Word-by-word:** split text into spans; stagger each by 0.06–0.1 s; each pops with `outBack`.
- **Whip transition:** outgoing scene moves 200–400 px and blurs (`filter: blur()`, sparingly) in 0.15 s; incoming enters from the opposite side with skew.
- **Zoom punch:** whole stage scales 1 → 1.08 on a beat and eases back over 0.3 s.
- **Burst lines / confetti:** generate SVG lines/shapes from `rnd(i)` so they're identical every render.
- **Stamp:** element drops from scale 1.6 and rotation −12° to 1 and −6°, with a shake and a slight ink-spread (grow a blurred shadow).
- **Logo sting:** pieces of an SVG logo (user-supplied) fly in from different directions, lock together on the beat, then a shine (a skewed white gradient bar) sweeps across.

## Composition

- One focal element per beat; everything else dims or exits.
- Big type: 160–360 px for hero words on 1080-wide frames; ≤ 3 words per line.
- Heavy, condensed or black-weight sans for hits; a plain sans for small supporting text.
- Two colours plus neutrals: background, ink, one hit colour. The hit colour appears only on the thing that matters.
- Grain or texture at 5–8 % opacity stops large flat areas from banding in compression.

## Sound design notes (for the editor)

- Whoosh 0.1–0.2 s before whips, a sub-boom or snare hit on slams, a tick per counter step (or a rising riser), a "pop" on bounces.
- Use royalty-free libraries or the platform's licensed music; don't put copyrighted tracks into a deliverable without the user's licence.

## Common mistakes

- Everything moves all the time → nothing hits. Hold still between impacts.
- Text gone before it can be read: give each phrase ≥ 1.2 s on screen.
- Shake reveals the page edge: keep page background the same colour as the stage, or overscale the stage slightly.
- Timing based on real time or random numbers → the render differs from the preview. Derive everything from `t`.
- Highlight behind light text → unreadable. Switch text colour or use an outline.
