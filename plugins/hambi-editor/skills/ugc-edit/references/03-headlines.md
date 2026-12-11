# Category 3: TikTok-native headlines, hook text and titles

Covers every piece of on-screen text that isn't a caption: hook text, titles, headlines, list overlays, "POV:" lines, offer callouts.

Style is fixed by `ugc-standards.md`:

- **UO1:** a white rounded box with black TikTok Sans Semibold text, centred at the top of frame inside the safe zone. It should look like TikTok's own text tool: not branded, not half-styled lo-fi.
- **UO2:** each line appears on the word it matches in the VO. Drop any overlay line that isn't said.
- **UO3:** lists build line by line with the VO. If a stack would cover the creator's face, show one line at a time, bigger.
- **UO4:** break long copy into short lines. Never one run-on line with stray punctuation.
- **UO5:** overlay copy must match the VO. Where the ticket copy contradicts the VO, flag it and follow the VO.
- **H1:** every hook has hook text at the top that works with the sound off.

If the Brand Guide (category 5) is on and sets a UGC overlay style, it wins. Otherwise keep the native style even for brands with strong HP styling, and note it.

## 1. Copy

- Source: the ticket's on-screen text column and hooks table, or the prompt. Word for word, the user's spelling and capitals.
- No copy for a hook → burn a `[HOOK TEXT] H2` placeholder and suggest 2 options under open questions. Never ship invented copy as final.
- Offer text, prices and percentages must match the ticket exactly (E2). Never invent a number.
- Sentence case unless the brand says caps (S7). Native Apple emoji only if the ticket uses them.
- Split into lines of roughly 3–6 words, broken at natural phrase boundaries (UO4). Show the split in the cut sheet so the user can change it.

## 2. Timing

- **Hook text / title:** on from the first frame of the hook until the hook section ends (or until the ticket's next card). Minimum 2 s on screen (S9). **Default: hook section only, off at the hook → body cut**, with captions coming back wherever they were hidden as repeats of the headline. Keep it for the whole video only if the reviewer confirms that, even when the ticket says "pinned for the whole video": on Voy C10 the ticket said pinned and the reviewer wanted it off at the body. When the ticket says pinned, show the hook-only version in the style frames and flag the choice under open questions.
- **Body headlines and lists:** each line comes on at the first frame of the word it matches (UO2), from the word timings in `asr.json` mapped to the timeline. Lists use the build steps (UO3).
- A new headline replaces the previous one; don't stack two separate headlines.
- Captions keep running under headlines, except where the caption reads the same as the headline on screen: then only the headline shows (category 2, step 5). Pass each headline's start, end and text to the caption build.
- Nothing over the end card unless the end card is designed for it.

## 3. Build the cards

Write `cards.json` (see the docstring in `scripts/headline_cards.py`), then:

```
python3 scripts/headline_cards.py cards.json work/cards --font work/fonts/TikTokSans-600.ttf
```

- Defaults: 54 px text, top edge at y=290, max width 960 px, TikTok's own text background (`"mode": "lines"`): one box per line sized to its text, lines touching, outer corners rounded, inside corners joined with a concave curve. This is the look reviewers asked for ("inside corners connected"). Use `"mode": "block"` only if the ticket or Brand Guide shows a single box.
- Emoji in the copy (e.g. 👇 ✅ ⭐) are drawn as Apple emoji PNGs (emoji-datasource-apple, fetched and cached by the script); TikTok Sans has none. If they can't be fetched the script stops rather than draw a non-Apple emoji; `--emoji-dir` takes a folder of PNGs for offline use. A `WARN: font has no glyph` line (e.g. → in TikTok Sans) means that character would show as a box: change the copy or the font.
- `"build": true` writes `<name>_stepN.png` for line-by-line lists.
- Per card, `"style": {"y_top": …, "size": …}` overrides placement or size.
- A line too wide is shrunk and reported: shorten the line rather than accept tiny text.

## 3b. Disclaimers and legal lines

When the script or ticket gives a disclaimer or restrictions line (e.g. an end-card "Requires a free online consultation…"):

- Copy it word for word, even if the grammar looks off; flag the wording under open questions instead of fixing it.
- Same box style, at caption size: `"size": 49` in the card matches the 65 px burned-in captions. Use `"text": …, "wrap": true` so it wraps to `max_w`.
- Place it under the captions, top around y=1340 (about 150 px under the 62% caption line), unless the user says otherwise.
- On screen for the time the script says (e.g. the last 3 s), in every hook. Captions stay on above it.

## 4. Placement check

For each card, overlay it on a frame from every shot it sits over and check it doesn't cover the creator's face, the product or the pack label (S5). Use the OpenCV face detector if unsure (`pip install opencv-python-headless --break-system-packages`). If it collides, move it down in steps (keep it above the caption zone) or switch a stack to one line at a time (UO3). Record any moved card in `spec.json`.

## 5. Headlines-only run

When the user only wants titles on existing exports: probe each file, transcribe it if lines need word timing, build the cards, overlay them with the audio copied (`-c:a copy`), and deliver `<name>_titled_v<N>.mp4`.

## QC

- Every line said in the VO and on its word (UO2, UO5).
- White rounded box, black TikTok Sans 600, centred, top inside the safe zone (y ≥ 270), clear of faces and product.
- No line shrunk below 44 px without the user knowing.
- H1: every hook has hook text from its first frame.
