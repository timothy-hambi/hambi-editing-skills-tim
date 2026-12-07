# Category 1: Stitch raws to the script

Goal: one sequence per hook (hook section + body), built from the creator's raw files, following the script and the prompt's additional instructions, to `ugc-standards.md` section 3 (picture/VO sync) and section 4 (audio).

## 1. Read the script

- From the Notion ticket: the hooks table, the script table (section, line, visual, on-screen text), the Editor Ticket section, offer and T&Cs, variation count, persona, any names that appear.
- The Editor Ticket section and the prompt's instructions beat the planned script. Say which version of the script you cut to.
- Number the lines: `H1`, `H2`, `H3` for hooks; `B1`, `B2`… for body rows.
- Pick the mode:
  - **A. Dialogue:** the creator speaks to camera (most UGC).
  - **B. VO:** a separate VO file is supplied and cut to the creator's footage.
  - **C. Text-led:** no usable speech (ASMR, unboxing, B-roll only). Script lines become headline cards (category 3) over natural sound, usually with music (category 4).
  - If the ticket expects speech but the raws have none, stop and ask: text-led, or will they supply a VO?

## 2. Footage, proxies, transcripts

Follow `hp-editor-agent` step 3 (read `**/hp-editor-agent/SKILL.md`) for downloads, the disk-space check, the orientation check, proxies and transcription. In short:

- **Frame.io:** list the folder (save to disk, parse with `jq`), download originals with `curl -sSL` on each `download_url` straight away.
- **Drive:** the connector for files under ~20 MB; anything bigger or in a creator's personal folder → ask for a local download, then `device_stage_files`.
- **Local:** `device_stage_files` (max 50 files / 500 MB per call).
- **Probe** every clip: resolution, fps, rotation, `color_transfer`, `volumedetect`.
- **Proxies:** upright first, then `scale=1080:1920` (9:16) or `scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920` (other shapes; check the crop doesn't cut the subject). x264 veryfast crf 16, plus a mono 16 kHz WAV. Run 4K HEVC in the background (`nohup`) and poll.
- **Transcribe:** faster-whisper `small.en`, int8, `word_timestamps=True`. Save `asr.json` keyed by clip name.
- **Contact sheets** per clip: `fps=1,scale=160:-1,drawtext=text='%{pts\:hms}':x=4:y=4:fontsize=14:fontcolor=white,tile=10x3`. Read them to know what each clip shows.
- **Corrections table:** every misheard brand or product word (row · heard → correct).

## 3. Match script lines to takes

For each script line, find every take of it in the transcripts with fuzzy matching (tolerate mishearings and small ad-libs).

Pick the take in this order:

1. A take the prompt or ticket names ("use take 2 for H1", a Frame comment on a shot link).
2. Creator or videographer labels (Best Take > Alternate; never Do Not Use).
3. Otherwise the cleanest complete take: every word said, no stumble or restart, natural delivery, eyes to camera, product in shot when the line names it. When takes are equal, prefer the later one (creators usually improve).

List in the cut sheet which takes came from labels or instructions and which from transcript matching. Strong off-script moments (a better ad-lib, a real reaction) go in an **Alternates** list with source and in–out, never into the cut unless the user approves.

Lines that were never recorded go in the cut sheet under **Missing lines** with a suggestion (headline card, text-led beat, or ask the creator). Never fake a line.

## 4. Tighten

- In/out: 3-frame head, 5-frame tail around kept words.
- Remove intros ("okay, go"), fillers, restarts and stutters. Pauses over 0.3 s come down to about 0.14 s, using a 10 ms dB envelope with a guard so no kept word is clipped. Verify every kept word survives.
- **UA1:** where a jump cut clips the end of a line into the next, leave ~0.3 s, filled with the creator's own room tone from a natural pause (never digital silence), and cover it with a slowed static shot.
- Keep the energy native: UGC can keep a breath or a laugh if it feels real. Don't over-polish into an ad.

## 5. Structure

- **Body:** body lines in script order (or the order the prompt asks for).
- **Hooks:** one sequence per hook: the hook's lines, then the body. If the hook flows into the body mid-sentence in the script, keep that flow.
- **B-roll / product shots:** place each on the words that describe it (UV1); in comparisons, the cheap product on its words, the hero product on its words. Pool shots across hook files (UV2), but never repeat a shot within one hook. Slow static shots to fill time (UV3), never talking heads or lip sync.
- **Talking-head stretches over ~5 s** (B5): break them up with on-story B-roll from the raws. Nothing suitable → a `[BROLL] P03 — description` placeholder and a cut-sheet row. This skill doesn't search client libraries or stock by default; if the user wants that, follow `hp-editor-agent` step 3b.
- **CTA / end card:** the current end card from the ticket or Brand Guide (category 5). If there's none or it's unclear which is current, a `[END CARD] — <product / offer>` placeholder and a question. Never build one from scratch. Captions stop before it (E4).
- **Length targets:** from the ticket or prompt. Flag any hook more than 10% over.

## 6. Cut sheet (approval gate)

`<CLIENT>_<CONCEPT>_CutSheet_v<N>.md` in `/mnt/user-data/outputs/<CLIENT>_<CONCEPT>/`:

- **Header:** ticket, mode, script version used, Brand Guide on/off (with hub link), music status.
- **Prompt instructions:** each one and how it was applied.
- **Timeline per hook:** # · Section · Line (as heard) · Src clip · Source in–out · Timeline in–out · Picture.
- **What the creator says vs the ticket:** changed words, so captions follow the audio.
- **Captions** (category 2) and **Headlines** (category 3) summaries.
- **Placeholders, missing lines, alternates, corrections.**
- **⚠️ items** (rotated or cropped clips, partial fixes) and **open questions** (conflicts between sources, per the order of authority).

Render 4–5 **style frames** (tone-mapped stills with the planned headline and caption burned in, `hstack`ed into one JPG). Send the cut sheet and the style frames, keep the chat summary short, and ask for `APPROVED vN` or tweaks.
