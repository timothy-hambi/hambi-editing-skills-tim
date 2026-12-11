# Premiere handoff (final project files)

Runs only when the user sends `Approved vN` (the concept is signed off). The MP4s for that version are already on Frame from its round (category 7), so nothing is uploaded here. The project files go to the job's `Premiere/` folder on the CLAUDE EDIT shared drive (`../../hambi-editor/references/job-files.md` §7) and are never uploaded to Frame.io.

Check first that the approved version is the latest in `spec.json`. If any notes from the last round are still open, list them and ask whether to ignore them.

## 1. Handoff folder

Everything goes into the job's `Premiere/` folder on Drive (`CLIENT / CLIENT CM# / CLIENT CM# UGC C# / Premiere/`). Create all six folders, even the ones that stay empty:

```
Premiere/
  <CLIENT> CM<n> UGC C<n>_v<N>.xml
  README.md
  subtitles/<CLIENT>_<CONCEPT>_H<n>_Subtitles_v<N>.srt   (one per hook, full captions incl. removed repeats)
  subtitles/<CLIENT>_<CONCEPT>_H<n>_Captions_v<N>.ass    (one per hook, the exact burned-in captions)
  cards/<card>.png                                     (every headline PNG and build step used)
  music/<track file>                                   (only if a supplied track was used)
  fonts/TikTokSans-600.ttf                             (or the brand font used)
  vo/                                                  (a supplied VO, if any)
  footage/                                             (B-roll or stock pulled into the edit, if any; never the raws)
```

If the concept is approved again later, the new files sit next to the old ones with their own `_v<N>`; never overwrite an earlier handoff.

## 2. The XML

One FCP7 xmeml v4 file, `<CLIENT>_<CONCEPT>_ALL_HOOKS_v<N>.xml`, with a bin holding one `<sequence>` per hook (1080×1920, 30 fps), built only from `spec.json`.

**Nest the shared body.** When the hooks share one body (the same body segments in every hook, including the same take from separate hook files found by `shared_take.py`), build the body once as its own sequence, `<CLIENT>_<CONCEPT>_BODY_v<N>`, with its own V1–V3, A1 and caption-free cards, and place it in each hook sequence as a single nested clipitem (`<clipitem>` whose `<sequence id="…"/>` references the body sequence) right after that hook's own segments. A body edit then changes every hook at once. Rules:

- Declare the body sequence in full once (first in the bin), then reference it by id in each hook.
- The hook's music (A2) and the hook-to-body captions stay in the hook sequence; body-only cards (dose card, disclaimer, CTA cards) live inside the body sequence.
- Where the body comes from a different file per hook (same take, different offsets), nest the body built from the first hook's file and note in the README that the other hooks' original body clips are interchangeable (same take); mention the offset.
- If the bodies differ between hooks (different takes or cuts), don't nest: build each hook flat, as below.

Each sequence (hook, or nested body) is built like this:

- **V1:** a clipitem per segment (`start`, `end`, `in`, `out` in frames), speed changes as a `timeremap` filter with `speed` as a percentage. `pathurl` points at the **original** raw files on the user's computer, not the proxies. Rotated or cropped sources get Basic Motion rotation, scale and position matching `spec.json`; 4K portrait sources get scale 50%.
- **V2:** B-roll and placeholder clips, if any.
- **V3:** headline card PNGs from `Premiere/cards/` as `<stillframe>TRUE</stillframe>`, timed as in `spec.json`.
- **A1:** the creator's audio, following the V1 segments.
- **A2:** the music file from `Premiere/music/`, at the level in `spec.json`, if there is one.
- Each file is declared in full once, then reused as `<file id="…"/>`.
- `pathurl` format: `file://localhost/<url-quoted path>` (Windows: `file://localhost/G%3a/…`). Raws point at the editor's local copy (`raws_root` in their setup file, or the connected folder they came from); everything in `Premiere/` points at its Drive for desktop path, `<drive_root>/CLAUDE EDIT/<project path>/Premiere/<folder>/<file>` (job-files §8).
- **Markers at frame 0:** grade (HLG source: set SDR or apply the conversion LUT), loudness (the render was −14 LUFS; clips are at 0 dB), captions (import the SRT and style it, or use the ASS reference), cards (flattened PNGs; rebuild as Essential Graphics if the text needs editing), plus any speed or framing approximations.

**Validate:** the file parses (`xml.dom.minidom`), the sequence count equals the hook count (plus one for a nested body), every nested clipitem references the body sequence id, clipitem ids are unique, each file id is defined in full only once, and every `pathurl` points at a raw file whose local path is known or at a file in the `Premiere/` package. If a raw file's local path isn't known (raws only came from Frame.io or Drive), ask where they're saved locally before writing the XML; with no answer, point at the file name and say in the README that one relink is needed.

## 3. Captions

- **SRT:** the full caption track per hook, one-line cues. This is what Premiere imports (File → Import, then drag onto the sequence as a caption track).
- **ASS:** the exact styled captions that were burned into the MP4 (TikTok Sans 600, white, 4 px black stroke, 62% height, repeats of headlines removed). Premiere can't import it; it's the style reference, and it can be burned onto a re-export with FFmpeg.
- Say in the README that the SRT includes cues hidden in the MP4 because they repeated a headline, and list their times, so the editor deletes them after import.

## 4. README.md

Short, following job-files §7:

- Ticket, approved version, date, Frame links to the uploaded MP4s.
- How to import: File → Import the XML (one bin, one sequence per hook, plus the nested BODY sequence when the hooks share a body; edit the BODY once and every hook updates), then the SRTs.
- Fonts: the real brand fonts to swap in where a stand-in was used for the burned-in render (e.g. Gotham for Montserrat Bold).
- Caption style to rebuild: font, size, colour, stroke, position.
- Headline cards: flattened PNGs on V3; the copy for each card, so it can be retyped as Essential Graphics.
- What doesn't carry over: grade, loudness, caption styling, card editability, any approximations.
- Captions to delete after SRT import (repeats of headlines).

## 5. Save it

Upload each file to its folder with `create_file` (`disableConversionToGoogleType: true`; binaries such as PNGs, fonts and music as a `base64Content` file reference, `sha256:<hex>:<path>`). Don't upload the raw files; the XML points at them where they already are.

In chat: the Drive link to `Premiere/`, one line per folder that has files, and an offer to test-import it through the Premiere MCP if Premiere is open. Then save the final checkpoint (`stage: "closed"`).

**If Drive isn't reachable:** send the files in chat as attachments and say they couldn't be saved to Drive.
