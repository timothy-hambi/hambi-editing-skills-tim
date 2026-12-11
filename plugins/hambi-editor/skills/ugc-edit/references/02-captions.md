# Category 2: TikTok-native captions

Style is fixed by `ugc-standards.md`:

- **UC1:** TikTok Sans Semibold (weight 600), white, **4 px black stroke**, no shadow. Proxima Nova Semibold with the same stroke is accepted only with a full licensed font file the user supplies (web-kit subsets miss glyphs).
- **UC2:** one cue on screen at a time; a cue ends exactly as the next begins; lines never stack.
- **UC3:** one line per cue (two at most, only where asked), centred at about 62% of frame height, clear of the bottom 35%.

If the Brand Guide (category 5) is on and it, or the brand's approved UGCs, set a UGC caption style, that wins over UC1. A brand font used for HP edits doesn't automatically apply to UGC: only switch if the hub (or `brand-hubs/<client>.md`) says so for UGC/captions, or the approved references show it; otherwise keep TikTok Sans and note it.

**Boxed brand style** (e.g. Revive: white caps on a square `#A76B87` box, Gotham Bold): `captions_ass.py ... --box "#A76B87" --pad 14 --upper` with the brand font (or its stand-in, e.g. Montserrat Bold for Gotham, made static with fontTools `instancer` at wght 700). Headline cards take the same colours: `headline_cards.py` style `{"box": [167,107,135], "text": [255,255,255], "radius": 0}`.

## 1. Fonts

```
python3 scripts/fetch_fonts.py work/fonts --weights 600
```

Prints the TTF path, its family name and any missing glyphs. TikTok Sans has no ★; never put a star glyph in a caption.

## 2. Words and line breaks

- **Wording:** captions follow what's actually said (C1). Where the line was said word for word from the script, use the script's punctuation and capitals; where it changed on the shoot, follow the audio with standard grammar (C8) and list it under *What the creator says vs the ticket*.
- **Punctuation stays on the cue (C7, C8).** Keep full stops, commas, question marks, ellipses and capitals exactly as the script has them, including on the last word of a cue ("The cap.", "Hair loss."). Never strip end punctuation. Build it by writing each clip's caption text in full (audio wording + script punctuation), then aligning those tokens to the transcript's word timings (difflib on normalised words); replaced or extra words share the time span of the audio words they replace.
- A punctuated word ends its cue. A lone short word that ends a sentence joins the cue before it ("nobody tells you,"), not the next one. If that would make the cue too wide, pull the previous cue's last word down instead, so no sentence-ending word stands alone ("after all.", not "all."; UC6).
- **Product names stay on one cue (UC4).** Treat the full product name as one token ("Revive Enhanced Plus"; `caption_words.py --product`), never split it across cues, and hold the cue until the next word is actually spoken. Where the name needs emphasis, make it a title card instead.
- **Accuracy:** brand and product names exact (C4), numerals (C5), UK spelling and £ for UK clients (C6), caption spelling matches overlay spelling (C3).
- **Breaks:** if the user marked the script with "/", each chunk is one cue, worded exactly as marked; never re-break them, flag cues over ~32 characters instead. If they replied "default": up to 4 words per cue when every word is short, up to 2 when any word has 6+ letters. A script row end always ends a cue.

## 3. Timing

Place each word in the take it's actually spoken in, then align the chunks: `python3 scripts/caption_words.py work/spec.json work/asr.json H1 --wav-dir wav --product "<Product Name>" --out work/H1_words.json`. Whisper's word spans run across the pauses you removed, so a word can land in the wrong piece: captions change early, or words swap order ("no have idea"). The script uses the word's midpoint, then its start, then the next piece, and keeps word order. Check it against the per-piece re-transcriptions from category 1; where a word still sits in the wrong piece (RC C4: "has" before "10,000"), pass `--force word@<source time>` and note it in the cut sheet.

Then align each chunk to those timeline words:

- Start on the **voice onset** of the first word, not the transcript's word start (whisper starts are often early after a pause, so cues change before the line is said). Take the first 10 ms frame above −40 dBFS from 0.15 s before the word's start; if that lands after the word's end (a very quiet word), keep the transcript start. Snap to a frame.
- Keep word start times at least 0.08 s apart before chunking, so a quiet word can't collapse into a zero-length cue and vanish.
- Merge any cue shorter than 0.3 s into a neighbour (back if the previous cue has no end punctuation, otherwise forward, up to ~28 characters; ~20 for capitals in a wide brand font).
- Hold until the next cue if the gap is under 0.5 s; otherwise end 0.1 s after the last word.
- Minimum 6 frames, no overlaps, cue order matches the script.
- A chunk with unspoken words goes under *Subtitle mismatches* in the cut sheet; never drop it silently.
- No captions on the end card (E4) unless the Brand Guide wants them: list its time range as a hidden range.

Write the cues into `spec.json` (`hooks.<H>.captions`), then the SRT per hook from the same cues.

## 4. Build and burn

```
python3 scripts/captions_ass.py H1.srt H1.ass --font work/fonts/TikTokSans-600.ttf \
        --size 65 --stroke 4 --y 0.62 --hide 24.2-27.0 --headlines H1_headlines.json
```

Then in the render: `...,ass=H1.ass:fontsdir=work/fonts` as the last video filter, so captions sit on top of headlines and B-roll.

- `--size`: 65 px is the default (UC1). Go smaller only when a single cue won't fit the 900 px safe width. Keep one size per edit.
- The script warns about cues wider than 900 px. Don't re-break marked cues; flag them.
- If a face or the product sits at 62% for a stretch, move captions for those cues (S5): a second ASS style or a per-cue `\pos`, noted in the cut sheet.

## 5. Captions and headlines together (no repeats)

Captions stay on while a headline, hook text or title is on screen. The one exception (UC5): a caption that **repeats the whole headline** (every word of the headline appears, in order, in the cue) is removed for that stretch, so only the headline shows. A caption that just shares a few words with the headline ("actually taking." under "HOW MUCH ARE YOU ACTUALLY TAKING?") stays on.

- Pass every headline's on-screen time and text to the caption build with `--headlines <H>_headlines.json` (`[[start, end, "text"], ...]`, from `spec.json` `hooks.<H>.headlines`). The script removes repeated cues and reports each one.
- List removed cues in the cut sheet under *Captions removed (repeat of headline)*, and keep them in the SRT (the SRT is the full caption deliverable).
- This overrides `editing-standards.md` S6 on UGC edits. Also hide captions where the ticket asks or where a headline stack reaches the caption zone.

## 6. Captions-only run

When the user only wants captions on an existing export: probe it, transcribe it, build cues (ask for "/" marks or "default"), render the ASS over it with the audio copied (`-c:a copy`), and deliver as `<name>_captioned_v<N>.mp4` plus the SRT.

## QC

- Every cue one line (unless asked), inside 62% ± its height, never in the bottom 35%.
- No two cues overlap; nothing on the end card.
- No caption repeats a whole headline that's on screen at the same time; partial overlaps stay on (UC5).
- Product names on one cue (UC4); no lone sentence-ending word (UC6).
- The last CTA overlay reaches the final frame, tail padding included (UO6): apply any tail `tpad` before the overlays, not after.
- Stroke visible on light and dark shots (check a frame strip on the brightest shot).
- C1–C8 pass; UC1–UC3 pass.
