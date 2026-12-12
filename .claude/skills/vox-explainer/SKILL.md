---
name: vox-explainer
description: Turn a question or topic into a Vox-style explainer, the genre of curious, evidence-led video essays that open on a puzzle, walk through the "why" with charts, maps and highlighted documents, and land on a clear takeaway. Produces a narration script with a shot-by-shot storyboard for a reel, Short or long video, and can also build the same story as a scrolling explainer web page or carousel. Use when the user asks for an explainer, a "why does X happen" video, a video essay, a reel or carousel that teaches something, or names Vox, "Vox-style" or "explainer" — including CoreBath topics such as why bathrooms leak, what waterproofing does, or how a renovation is priced.
---

# Vox-style explainer

An explainer answers one question a viewer already half-wonders about, and makes them feel smart by the end. The genre is defined by its structure and visual grammar, not by any one outlet's branding. Make it **original**: never use Vox's name, logo, fonts, music, title cards or a narrator's likeness in the output. "Vox-style" describes the method only.

## 1. Pin down the brief (ask only what you can't infer)

- **The question.** Rewrite the topic as a single question starting with *Why*, *How* or *What happens when*. "Waterproofing" → "Why do so many new bathrooms in India leak within two years?" If the user gave a statement, find the question hiding in it.
- **Format and length.** Default to a 60–90 s vertical reel (9:16). Other options: 3–5 min horizontal video, 8–12 min deep dive, 8–10 slide carousel, or a scrolling web page. Word budget for narration ≈ 150 words per minute.
- **Audience.** Default: smart, curious non-experts. For CoreBath, homeowners in Indian cities planning a renovation.
- **Language.** Default English; if the user wants Hindi or Hinglish, write narration that way and keep on-screen text short and bilingual-safe.
- **Brand.** If it's for CoreBath, end with a soft, useful CTA (e.g. "Book a site visit" / "Follow for more"), never a hard sell inside the explanation.

## 2. Research before writing

Every factual claim in the script needs a source the user could check. Use web search where available; otherwise mark claims `[NEEDS SOURCE]` rather than inventing numbers. Never fabricate statistics, quotes, studies or headlines. Prefer primary sources (government data, standards like BIS/IS codes, manufacturer datasheets, peer-reviewed work, reputable press). Collect:

- 1 surprising number or fact for the hook.
- 2–4 load-bearing facts that carry the explanation.
- 1 concrete example, case or object the viewer can picture.
- The common misconception you're correcting.

Record sources in a list at the end of the deliverable, numbered to match `[1]`, `[2]` markers in the script.

## 3. Structure the story

Use this spine. Scale beat length to the format; a 60 s reel gets roughly one line per beat.

1. **Cold open / hook (0–5 s).** A striking image plus the question, or a surprising fact that creates the question. No intro, no "in this video".
2. **Stakes.** Why the viewer should care — money, health, time, everyday experience.
3. **The obvious answer — and why it's incomplete.** Name what most people assume.
4. **Zoom out: the system.** History, physics, incentives or economics that actually explain it. This is the core; use 2–3 steps, each one visual.
5. **The turn.** The "aha" that reframes the question — usually a hidden cause, trade-off or incentive.
6. **Back to the opening image,** now understood differently.
7. **Takeaway.** One sentence the viewer could repeat to a friend, plus what they can do about it. Then the CTA if any.

Writing rules:
- Conversational second person, short sentences, one idea per sentence. Read it aloud.
- Questions as transitions ("So why doesn't everyone just…?").
- Concrete over abstract: "a 5 mm crack behind the shower wall", not "structural issues".
- Numbers rounded and made relatable ("about the cost of a new phone", "one bucket a day").
- Be fair: present the strongest version of views you disagree with; say what is uncertain.

## 4. Storyboard with the explainer visual grammar

Every narration line gets a visual. Pull from the toolkit in `references/visual-language.md`: highlighted document clippings, animated maps, building-up charts, cutaway diagrams, paper/collage textures, kinetic on-screen text, archival or B-roll footage, and the "zoom into the detail" move. Change the visual roughly every 2–4 seconds. One visual idea per shot.

## 5. Deliverable

Default output is a production-ready script document in this layout (see `references/script-template.md` for a filled example):

1. **Title options** (3) and **hook line**.
2. **One-line takeaway** and **format** (length, aspect ratio, language).
3. **Script table** — columns: `#`, `Time`, `Narration (VO)`, `On-screen text`, `Visual / motion`, `Source`.
4. **Asset list** — footage, photos, charts to build, maps, documents to screenshot, with notes on rights (use own footage, licensed stock, or public-domain/CC sources; don't lift clips from other creators).
5. **Music & sound** — mood and pacing notes only (e.g. "minimal ambient pulse, drops out at the turn"); recommend royalty-free libraries, not specific copyrighted tracks.
6. **Captions / post copy** — platform caption, 3–5 hashtags, and an alt-text line.
7. **Sources** — numbered, with links.

Write the script to a Markdown file in the working directory (e.g. `explainers/<slug>.md`) unless the user asked for a doc or page elsewhere.

### Optional extras (offer, or do when asked)

- **Scrolling explainer page:** build the same story as a single HTML page where each beat is a full-screen step, charts animate on scroll, and highlighted quotes slide in. Follow the palette and type guidance in `references/visual-language.md`.
- **Carousel:** one beat per slide, ≤ 25 words each, slide 1 = the question, last slide = takeaway + CTA.
- **Chart data:** when a beat uses a chart, include the data table so an editor can rebuild it.

## 6. Self-check before handing over

- Can the takeaway be said in one breath? Does the hook pose the question within 5 seconds?
- Does every claim have a source or a `[NEEDS SOURCE]` flag? Any number that seems too neat — re-verify.
- Is the narration within the word budget for the length?
- Does each line have a visual, and does the visual *show* rather than repeat the words?
- Nothing in the output copies another outlet's branding, footage or music.
