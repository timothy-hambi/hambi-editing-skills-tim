# Shared QC checklist (every rendered round, every sub-skill)

`ugc-edit`, `ugc-revision`, `hp-editor-agent` and `iteration-editor` all run this file after every render, before anything is delivered, uploaded to Frame or put in Edit Review. Each sub-skill then runs only its own extras (listed at the end). A round that fails any item is fixed and re-rendered; it never reaches chat, Frame or Edit Review.

**The rule behind it:** never report a change as done without looking at it in the rendered file. Every item in the round's cut sheet or change sheet needs evidence (a frame, a close-up, a measurement). "The code was changed" is not evidence: on RC C6 v4 the renderer patch silently didn't apply, and Google emojis shipped while the sheet said Apple.

## 0. Build the evidence

Run the shared script once per rendered file:

```
python3 ../hambi-editor/scripts/qc_check.py --video out/<name>.mp4 --spec work/spec.json --hook H1 \
  --out work/qc/v<N>/H1 [--lufs -14] [--silent]
```

- It reads the hook's segments (cut points), cards, headlines and captions from `spec.json` to build the event list. Add anything the spec doesn't hold with `--events 3.0,4.33` (seconds).
- `--crops x,y,w,h;…` adds extra full-resolution close-ups (e.g. a product label, a disclaimer). Card and text boxes are found automatically from the card PNGs when `spec.json` lists them.
- `--silent` for a round that has no audio by design (loudness is then skipped, but the audio stream must still exist).

It writes `report.json` (measurements and PASS/FAIL) and these images to look at:

- `strip_events.jpg`: two frames either side of every cut and every text change;
- `closeups/*.png`: the first frame of every card/text box at **100% scale**, plus any `--crops`;
- `gaps.txt`: any frame range where no text card is on screen although cards sit on both sides of it.

Open the images with Read. A check passes only when you've looked.

## 1. Technical (from `report.json`)

| # | Check | Pass |
|---|---|---|
| T1 | Duration | Within 0.1 s of `spec.json` |
| T2 | Sync | Video and audio stream durations within one frame of each other |
| T3 | Join spot-check | The frame at one mid-video segment start matches that segment's first source frame (grayscale MSE on thumbnails; the sub-skill runs this, since only it knows the source path) |
| T4 | Loudness | Integrated within 0.5 LU of the target (−14 LUFS unless the skill says otherwise, e.g. iterations match the original), true peak below −1 dBTP. Skipped with `--silent`, but an audio stream must exist |
| T5 | Format | 1080×1920 (or the spec's size), the spec's fps, yuv420p, bt709 |
| T4b | Music level (rounds with a music bed) | The bed measures the target gap under the VO (house default 20 dB, ±1 dB) per `ugc-edit/scripts/music_level.py`; report the measured gap. Skip when there's no added music |
| T6 | Clean ends | No black or frozen frames at the head or tail; nothing runs past the last line (P8) |

## 2. Picture at every event (`strip_events.jpg`)

| # | Check | Standard |
|---|---|---|
| P1 | Every cut is clean: no flash frame, no 1–2 frame movement jump at pause cuts | P2, UV4 |
| P2 | **No text gap.** Where one card replaces another, the next is on screen the frame the last one ends; `gaps.txt` is empty or every listed gap is intentional and noted in the sheet | S11 |
| P3 | Text never covers the product, the pack label, faces or the CTA | S5 |
| P4 | Placement: nothing in the top UI zone; captions inside the safe zone; offer/CTA boxes may sit lower but clear of captions and side buttons | S4, UC3 |
| P5 | Split screens: both halves framed on the subject; ❌/✅ rows line up across the split with even gaps | UO8 |

## 3. Close-ups at 100% (`closeups/`)

Look at each one full size. Whole-frame strips are too small to judge these.

| # | Check | Standard |
|---|---|---|
| C1 | **Emojis are Apple's.** Compare against the Apple design: ✅ is a white tick on a bright green rounded square, ❌ is a flat red cross, 👇 is a yellow Apple hand. Google Noto (pale green box, rounder tick), Segoe or Twemoji is a FAIL | S7, UO7 |
| C2 | Fonts are the brand's (or the agreed stand-in, named in the sheet). No fallback font, no missing glyphs (empty boxes, "?") | S1 |
| C3 | Spelling and wording match the ticket/sheet word for word, UK spelling where the brand is UK | C2, C6, E2 |
| C4 | Box shape and colour match the brand guide (e.g. Revive: square corners, mauve `#A96D88`; Trajan only on a box) | brand-hubs/<client>.md |
| C5 | Legible on a phone: contrast holds over the footage; shadow soft, not harsh | S2 |

## 4. Sound

| # | Check |
|---|---|
| A1 | Listen across every join (or check the waveform): no clipped word or word tail (P2, P10), no click, no music jump |
| A2 | VO clearly above music; music audible under it (A2). Music starts where the sheet says |

## 5. The sheet, item by item

Go through every line of this round's cut sheet or change sheet (and every note being actioned). For each, name the evidence that shows it's done in the render: the strip frame, the close-up file or the measurement. Anything you can't point to is not done: fix it before delivering.

## 6. House checklists

Read the standards fresh from the repo every run (`standards/editing-standards.md`, plus `standards/ugc-standards.md` for UGC and `brand-hubs/<client>.md`), then run their pre-export checklists. Checklist items covered above don't need repeating; list only failures or N/A items.

## 7. Report

Put a short QC table in the round summary (and in the cut sheet's Checks section): T1–T6, P1–P5, C1–C5, A1–A2 and the sheet items, each PASS, FAIL (fixed and re-rendered) or N/A with a reason. Never write PASS for something you didn't look at.

## Sub-skill extras (run after this file)

- **ugc-edit / ugc-revision:** captions match the audio, one cue on screen at a time (UC1–UC6); hidden-under-headline captions are only full repeats (UC5).
- **hp-editor-agent:** subtitles one line, '/' breaks honoured; hook→body joins in the strip; B-roll on-story (B1).
- **iteration-editor:** the lock check (`scripts/lock_check.py`) passes on every locked range before anything else; standards run on changed sections only.
