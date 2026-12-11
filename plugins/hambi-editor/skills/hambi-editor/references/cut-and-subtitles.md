# Cut and subtitle rules (shared)

Plugin-level rules for picking takes, tightening, structuring hooks and body, and writing subtitles, plus pointers to the helper scripts. Moved here from `premiere-script-prompt` (retired) so the editing sub-skills don't depend on it. Read it when a sub-skill points here; it isn't needed for routing or Frame delivery.

Used by: `hp-editor-agent` (steps 1b, 4 and 6). `ugc-edit` has its own UGC tightening and caption rules (`ugc-edit/references/01-stitch.md`, `02-captions.md`) which win on UGC edits; `iteration-editor` can use the timecode helper.

## 1. Pick takes and cut points

For each script row:

- **Find the take.** Start from the Frame.io comment range. If there's no comment, or the comment is only a start point, find the take whose words best match the scripted line, preferring the last complete clean take. Where several takes exist, list the others under "Alternates" with their timecodes.
- **In point:** 3 frames before the first word of the line, but never inside the previous word. Trim slate and pre-roll talk ("three, two, one, action", "okay, so") unless it serves the edit (e.g. "Final question." before the last Q). If the slate ends ≤2 frames before the first word, cut on the first word and flag it ⚠️ to check by ear.
- **Out point:** ~5 frames after the last word ends, never into the next word or crew chatter.
- **Q&A formats:** if the founder speaks the question, keep it unless the user says the text card replaces it, and flag that cutting spoken questions is an easy runtime saving.
- **Ad-libs:** when what was said differs from the ticket's script, use what was said, and note material differences (new claims, dropped lines).
- **Frames:** snap source in/outs to whole source frames. When source and output frame rates differ, each segment's length is floor(out ÷ T) − floor(in ÷ T) frames (T = output frame duration); lay out timeline positions in whole frames from those.
- Frame.io comment ranges are hand-dragged and often start on the slate or end mid-chatter: use them to choose the take, never as final cut points.

## 2. Tighten (default for ads unless the user says otherwise)

Remove, inside each chosen take: **answer intros** ("Okay, I love this question. So", "Well,", "Yeah.", "That's a great question"), **fillers** (um, uh, er), **stutters/repeated words**, and **pauses** over ~0.3 s (closed to ~0.14 s). Keep spoken questions in Q&A formats unless told otherwise. Each removal becomes a jump cut, so a row turns into lettered segments (3a, 3b …).

Word timings alone can't find pauses: transcript engines (whisper, Frame.io) stretch each word's duration over the pause after it, and their start times run 0.1–0.5 s early. So measure the audio on mono 16 kHz WAVs:

1. Build a 10 ms dB envelope (30 ms smoothing). Per take: silence threshold = 5th percentile + 12 dB; speech level = median − 15 dB.
2. **Heads:** first sustained frame above speech level after the previous word, minus 0.06 s, rounded *down* to a source frame. If the previous (dropped) word runs straight into the first kept word with no silence ("Okay how…"), cut on the biggest level jump instead. Never reach back into the previous word.
3. **Pauses:** silences ≥ 0.30 s inside the take → remove [start + 0.07, end − 0.07], but never past a kept word's transcript start time (the guard that stops quiet words like "so", "if", "how", "here" from being cut).
4. **Intros/fillers:** remove from the silence before the dropped words to the silence before the next kept word (± 0.07 s).
5. **Check:** every kept word must overlap a kept segment. Print any lost word and fix it before showing the sheet. Spot-check a few heads against the envelope (speech onset should sit 0–3 frames after the in point).

Untranscribed fillers can't be found this way. Say so in the sheet's checks.

**Two-camera podcasts / interviews:** take each speaker's lines from **their own** camera and audio. Measure the A/B offset once from words both mics picked up (the same word's onset on each camera's audio), record it in the sheet, and use it to map times between cameras.

## 3. Structure: hooks and body

- With hook variations, build **one Body** (all body rows + CTA) and **one sequence per hook**: the hook segments, then the Body. One Body edit updates every hook.
- **Naming (Hambi):** `[Brand]_HM_CM[campaign #]_[Ad Type]_C[concept #]_Hook[#]`, e.g. `PF_HM_CM2_HP_C2_Hook1`; the Body is `…_C[#]_Body`. Single-word brands use the whole name; multi-word brands use the initials (Pore Favor → PF). Campaign, Ad Type and Concept # come from the ticket properties.
- **Format:** 1080×1920 (9:16) unless the ticket says otherwise.
- **Long bodies:** when the body runs far past the format norm, still deliver v1 as the ticket asks, and offer the cheapest tightening (cut spoken questions the text cards repeat, tighter pauses) as an open question for v2.

## 4. Subtitles (SRT, every cut with dialogue)

**Cue rules (Tim's house style, the "default" when the editor doesn't mark "/" breaks):**
- A word's length is its **letter count**: punctuation, apostrophes and digits don't count. **Short** = 1–5 letters; **long** = 6+ letters. Numbers and prices (`£23`, `100`) count as short.
- A cue holds **up to 4 words if every word is short**, and **up to 2 words if any word is long**.
- A cue always ends at a sentence end (`.` `?` `!`) and at a script-row change (new speaker or take). A cue never ends on a weak word (`to`, `of`, `a`, `on`, `the`, `and`, `like`…) when that word fits at the start of the next cue.
- **Text style (C8):** captions follow correct grammar from the script: keep full stops, commas, question and exclamation marks, apostrophes and capitals as the script writes them. Where a line is said word for word from the script, use the script's punctuation and capitals; where the speaker ad-libs, punctuate it the way the script would (sentence case, full stop at the end of a sentence). Don't strip end punctuation from a cue. Use UK spelling unless the client is US. `editing-standards.md` C7/C8 is the authority if anything here differs.
- Punctuation and capitals the transcript gets wrong against the script go in the corrections table like any other word change (`row · so → So,`).
- Apply client notes to the words, e.g. prices in currency format (`23 pounds` → `£23`, `50 to 100 pounds` → `£50 to £100`). A bare number that is a price in context gets the symbol via the corrections table.

**Timing:** each cue starts on its first word's timeline time (snapped down to a frame). It runs to the next cue when the gap is under 0.5 s (no flicker), otherwise to the last word's end + 0.1 s. Minimum 6 frames, no overlaps. Word times come from the transcript, mapped through the segment table: timeline = start_frame × T + (word − in_s), clamped inside the segment.

**Corrections table:** list every word the subtitles change from the transcript, as `row · heard → shown`: mishearings (`room` → `Rome`), dropped words (`working` → `wearing it`), fillers heard as words (`are` → removed), brand capitals (`noted` → `Noted`), punctuation from the script (`work` → `work.`), UK spellings (`favorite` → `favourite`) and price symbols (`100` → `£100`). These feed the helper's `fixes`; the cut sheet shows the table so the user can approve the wording.

**Which files:** `<Body>_Subtitles.srt` holds the Body's cues; `<HookN>_Subtitles.srt` holds **only that hook's own cues**, from 0 to the end of the hook. Body subtitles are never copied into a hook file, so a wording fix in the Body is made once.

**Checks:** run `check()` on every SRT; it must return no violations. Show the first ~12 Body cues and each hook's cues in the sheet as a preview, plus the cue count per sequence.

## 5. Timecode helper

`scripts/timecode.py`: `tc_to_sec` / `sec_to_tc` (including 29.97/59.94 drop-frame and 23.976), `parse_transcript` (SRT, VTT, timestamped TXT, Whisper JSON) and `validate` for a cut-sheet table. Import it from the plugin folder (`sys.path.insert(0, "<plugin>/skills/hambi-editor/scripts")`); don't copy it into the chat. SRT/VTT timestamps are real milliseconds, so the fps passed while parsing them doesn't matter. Snap every in/out to whole frames before validation and rendering.

## 6. Subtitle helper

`scripts/subtitles.py`: `subtitles(segs, transcripts, fps, seq_end, fixes)` builds one sequence's cues with the §4 "default" rule, `srt()` writes them and `check()` must return no violations. Inputs and an example are in its docstring. When the editor marked "/" breaks, use it for word timing and SRT writing only, and take cue boundaries from the markers.
