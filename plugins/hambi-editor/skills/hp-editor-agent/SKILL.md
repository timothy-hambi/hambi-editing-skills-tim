---
name: "hp-editor-agent"
description: "Rough-cut an HP/UGC ad from a Notion editor ticket + footage without Premiere: whisper transcripts, take picks, tightening, hooks + body, B-roll search across the client's Frame.io and Google Drive (Exact/Close/Placeholder), '/'-marked one-line SRT subtitles, FFmpeg render, every round uploaded to Frame by the hambi-editor plugin (CM# › INT › HP › C#, stacked per version) and reviewed there, job saved to the CLAUDE EDIT shared drive after every round so a new chat can resume it, Premiere package (XML, SRTs, cards) on Approved vN."
---

# HP Editor Agent (native rough cut)

Use this when Tim or an editor starts a message with **HP-editor-agent**, or asks to "rough cut / edit this ticket" without Premiere, and supplies a Notion editor ticket plus footage. The footage can be a Frame.io folder, Frame.io shot links, a Drive folder or a local folder.

It cuts from the ticket's script table, plus the build, but it **cuts in the cloud workspace with faster-whisper and FFmpeg** instead of driving Premiere:

- There is no Notion sub-page and no separate execute chat.
- Before cutting, it collects the subtitle line breaks (step 1b).
- It searches the client's Frame.io and Google Drive for B-roll before falling back to stock or placeholders, so editors don't have to supply every shot by hand (step 3b).
- It renders v1, then works through feedback rounds (v2, v3…). Notes come from Frame.io comments or chat. Every round is uploaded to Frame.io under `CM#` › `INT` › `HP` › `C#` (`CM#` › `INT` › `AI` › `C#` for an AI job), stacked on the previous version, by the plugin's Frame step (`../frame-delivery/SKILL.md`).
- **AI jobs:** when `ai-production` hands over with an AI shot map, the footage is the approved generated clips. Follow this skill as written, with the changes in `../ai-production/references/handoff.md` §3: every mapped shot is an approved pick, the soundtrack is transcribed instead of the clips, the B-roll search covers only unmapped beats, Frame rounds use job type `ai`, and notes that need a new generation go back to `ai-production`.
- After every round it saves the job to its folder on the **CLAUDE EDIT** shared drive (`CLIENT / CLIENT CM# / CLIENT CM# HP C#`, or `… AI C#` for an AI job), following `../hambi-editor/references/job-files.md`, so any chat can pick it up.
- When the edit is signed off with `Approved vN`, it delivers a **Premiere package** to the job's `Premiere/` folder on Drive: XML, SRTs, cards and B-roll.
- It logs each stage's workload and usage to the HP Editor Usage Log in Notion, so the cost of a run can be measured on the Team plan (step 10).

## Reference files

Load these on every run. A later file overrides an earlier one, so a client's rules beat the Style Library and the ticket beats everything.

1. **House standards:** `standards/editing-standards.md` (synced into the Project, or the local clone). This includes its Client overrides appendix.
2. **Style Library:** `<style_library>\<Category>\` on the editor's computer, at the path in their setup file (`../hambi-editor/references/job-files.md` §8; Tim's: `D:\Hambi\03. Claude\Style Library\`). Tim keeps adding categories and example edits (current categories: UGC Talking Head, UGC Non-talking head, Street Interview, Podcast). See step 2.
3. **Client rules:** read both of these on every run.
   - **Client guide:** `brand-hubs/<client>.md` in the repo (lowercase, hyphenated), if it exists. Tim adds these over time, so check the folder every run.
   - **Brand Hub:** the client's Notion Brand Hub, from the ticket's link first, otherwise by searching Notion for "<Client> Brand Hub". Never use an archived duplicate. Flag a hub marked WIP, OFFBOARDING or RE-ALIGNMENT. Read every image in it: settings screenshots give exact values, and an unticked checkbox means that setting is off.
   - **If the two disagree,** follow the client guide and list the conflict under open questions in the cut sheet, so Tim can bring them back in line. The Brand Hub fills in everything the file doesn't cover, such as the current CTA, end card and pack shots.
   - **If a source is missing:** with a client guide but no Brand Hub, carry on with the guide and say so. With more than one Brand Hub, ask which to use. With neither a file nor a hub, ask.
4. **The ticket:** what the ticket says wins. Flag any conflict with a client rule.

Find the repo with the order in `../hambi-editor/SKILL.md` → Shared sources (Project copy, local clone, public GitHub, else stop). If the computer isn't linked or the Style Library path isn't known, say so in one line and carry on without it.

## Workflow

### Before anything else: tools check

Look at your own tool list before the preflight.

- **Needed:** the Notion, Frame.io and Google Drive connectors. Without Frame.io or Notion, stop and say which one to connect. Without Drive, carry on but say in one line that the job can't be saved for a new chat, so it has to finish in this one.
- **Optional:** the computer tools (`device_list_dir`, `device_stage_files`). They're only used for the Style Library and footage kept on the editor's computer. Without them, say so in one line and carry on.

### Resume check (before the preflight)

Follow `../hambi-editor/references/job-files.md` §4. The job's folder is `CLIENT / CLIENT CM# / CLIENT CM# HP C#` (`… AI C#` for an AI job). On a resumed job, also:

- add 1 to `sessions` in the checkpoint's `usage` block (step 10);
- rebuild proxies only for the sources the sequences being re-rendered use, from the source links in `spec.json`. Don't transcribe again; `asr.json` has the word timings;
- carry on at step 8 (notes) or step 9 (approval), as `next_action` says.

### 0. Preflight

Report this as one short table. It's read-only, and any ❌ that blocks the job stops the run.

- **Notion:** fetch the ticket.
- **Frame.io:** run `mandatory_init` (account `eb4ebb8d-7328-4a67-b3ac-aa654a019fd1`), then read the footage folder.
- **Google Drive:** load the connector with `tool_search` ("google drive search files") and run one `search_files` for the client name. A missing connector doesn't block the run; it just means Drive B-roll falls back to a local download (step 3b).
- **Drive:** find the CLAUDE EDIT drive and walk the job's folder path (`../hambi-editor/references/job-files.md` §2) without creating anything yet. Note the path in the table.
- **Computer (optional):** `device_list_dir` on the Style Library.
- **Disk:** `df -h` on the workspace. Note the free space; step 3b checks each download batch against it.
- **Cloud tools:** check `ffmpeg -version`, and install faster-whisper with `pip install faster-whisper --break-system-packages`.
- **Usage baseline:** start the stage clock and ask for the before readings, as in step 10. This doesn't go in the table and doesn't block the run.

### 1. Read the brief

- **Fetch the ticket** with `notion-fetch` (`include_file_urls: true`). Pick out:
  - the properties: Ad Type, Campaign, Concept #, Variations, Persona, Due date;
  - the concept description, the hook variations, and the script table (section, line, visual, on-screen text, and any Shot Link per row);
  - the **Editor Ticket** section, which wins over the planned script;
  - client standing notes;
  - any images on the page, which are often feedback screenshots or end cards. Download them and look at them.
- **Live script:** if an Editor Ticket or a callout changes the script, use that version, and say which one you used.
- **Pick the mode:**
  - **A. Dialogue cut:** sync speech, such as a talking head, founder, interview or podcast.
  - **B. VO cut:** a separate AI or recorded VO file is supplied and cut to footage.
  - **C. Text-led cut:** no usable speech, such as packing, ASMR or B-roll only. Script lines become on-screen text over natural sound and a music bed.
  - If the ticket expects VO but the footage has none (see step 3), stop and ask: should it be text-led, or will they supply a VO file?
- **Naming:** `[Brand]_HM_CM[#]_[AdType]_C[#]_Hook[#]` and `…_C[#]_Body`. Multi-word brands use their initials (Cornish Seaweed → CS).

### 1b. Subtitle line breaks (ask before cutting; required)

Before starting the rough cut, ask the user, whether that's Tim or another editor, to mark where each subtitle should break to the next cue, using a **"/"**.

1. **Send the script.** Put the live script lines (each hook, then the Body) in one copy-ready block, one script row per line, labelled H1, H2, B1, B2…. Example:
   `B2: First, the Super Nutrient Set, / shampoo and conditioner. / Gentle on your scalp, / and it helps your hair / feel stronger.`
2. **Ask them to add "/".** Ask them to put a "/" wherever a subtitle should cut to the next one and paste the block back. Make three points in one line each:
   - Every subtitle is **one line** unless they say otherwise for a specific cue.
   - The subtitles are delivered as **SRT files**.
   - If they'd rather not mark breaks, they can reply "default", and the house rule in `../hambi-editor/references/cut-and-subtitles.md` §4 applies: up to 4 words if all words are short, up to 2 if any word is 6+ letters.
3. **Run steps 2–3 while waiting.** Style loading, downloads, proxies and transcription don't depend on the breaks. Don't render until the marked script, or "default", is back.
4. **Apply the markers:**
   - Each "/"-separated chunk becomes **one cue on one line**, worded exactly as marked: their spelling, capitals, £ symbols and punctuation. Follow sentence grammar (standards C8): keep full stops, commas, ? and ! at the end of a cue, and start the cue that opens a new sentence with a capital.
   - Where the punctuation comes from:
     - **Line said word for word from the script:** the script's punctuation and capitals.
     - **Line changed on the shoot** (words added, dropped or reworded): the cue text follows what was actually said, with standard English grammar. List these lines in the cut sheet under *What she/he says vs the ticket*.
   - A row end always ends a cue, even with no "/".
   - Line breaks inside a cue are only allowed where they asked for them (e.g. "two lines here" or a `//` inside a chunk). Otherwise never wrap.
5. **Time each cue from the transcript.** Align each chunk's words to the kept words, using fuzzy matching that tolerates mishearings and small ad-libs. A cue starts at its first word's time (snapped down to a frame). It holds until the next cue if the gap is under 0.5 s, otherwise it ends at its last word's end + 0.1 s. Minimum length is 6 frames, with no overlaps.
6. **Mismatches:**
   - A chunk with words that were never spoken (dropped in the cut, or an ad-lib) is listed under *Subtitle mismatches* in the cut sheet. Never silently drop it.
   - Spoken words that sit in no chunk are added to the nearest chunk and flagged.
7. **Check before delivery:**
   - Every cue is a single line, unless a break was requested.
   - Flag any cue over about 32 characters as a ⚠️, but don't change it, because their marks win.
   - Times increase and nothing overlaps.
   - Cue order matches the marked script.
8. **Mode C (text-led):** the "/" markers set the on-screen text cards instead. Each chunk is one card, timed to the visual beat it describes.

### 2. Load the style

1. **Pick the category.** Choose it from the ticket's Ad Type, the concept and the footage, e.g. "UGC Non-talking head" for a packing POV, or "Podcast" for a two-camera chat. Say which category you chose, and flag it if you had to pick the closest fit.
2. **Use the cached profile if it's current.** If `Style Library\<Category>\_style_profile.md` exists and is newer than every video in that folder, use it.
3. **Otherwise build or refresh it.** Stage the category's videos, at most 3 per call, and measure each one:
   - duration, cut points (`select='gt(scene,0.25)'`), average and minimum shot length, and cuts per second;
   - time to first cut and how long the hook text stays up;
   - from a contact sheet (`fps=1,scale=180:-1,drawtext=%{pts\:hms},tile=10x4`): caption position, size, box colour, highlight colour and words per line;
   - text-card style, B-roll ratio and split screens;
   - music and SFX pattern, and integrated loudness.
   Write the results to `_style_profile.md`: measured targets, patterns, and 1–2 timestamped good moments per video. Commit it with `SendUserFile`, then `device_commit_files` using the returned fileUuid.
4. **Inspo file:** a file named as the inspo in the ticket (e.g. `<Client> CM4-C18-inspo video.mp4`) is a reference **for this job only**. Never add it to the profile.
5. **Summarise the style.** Put a short "Style applied" block in the cut sheet: target shot length, caption style, hook text, music and SFX, and loudness.

### 3. Footage, proxies and transcripts

- **Frame.io folder:** `list_folder_children` results are large, so let the tool save them to a file and parse with `jq` (name, id, duration, `download_url`). Download the originals in parallel with `curl -sSL`, using each `download_url` straight away.
- **Shot links** (`/view/<id>?c=<comment>`): read the comments with `read_comments`. A comment means "use this take"; the transcript decides the exact frames.
- **Videographer take scores:** if takes are marked Best Take, Alternate or Do Not Use (in file names, Frame.io labels or comments), use Best Take first, fall back to Alternate, and never use Do Not Use. Say in the cut sheet which takes came from scores and which from transcript matching.
- **Drive:** download the main footage the same way as Drive B-roll (step 3b, point 6). A creator's personal folder lists as empty through the connector, so ask for a local download and stage it.
- **Before any download batch,** add up the file sizes and check them against `df -h`, allowing about 1.5× for proxies and WAVs. If the batch won't fit, stop and say so before downloading anything.
- **Probe each clip:** resolution, fps, rotation, colour transfer (`arib-std-b67` = HLG HDR) and audio level (`volumedetect`).
- **Proxies:** 1080×1920 at the source frame rate, x264 `veryfast` at crf 16, plus a mono 16 kHz WAV per clip. Never stretch a clip to fit:
  - **Check which way up every clip is first** (see the orientation check below), and fit the clip only after it's upright. A portrait clip that was saved on its side is rotated, not cropped.
  - **Already 9:16:** `scale=1080:1920,fps=<src>`.
  - **Any other shape** (landscape, square, 4:5): fill the frame and centre-crop with `scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=<src>`.
  - Look at a frame from every cropped clip. If the crop cuts off the subject or the product, shift the crop (`crop=1080:1920:x:y`) or ask the editor how they want it framed.
  - Record each cropped clip's original size and crop offset in `spec.json`, and list them in the cut sheet under ⚠️ so the framing gets checked.
  - On 4K iPhone footage this is slow, so **run it in the background** (`nohup bash script &`) and poll. A foreground call times out at about 10 minutes.
  - Write each proxy to `*.tmp.mp4` and rename it when done.
- **Orientation check** (every clip, before its proxy is made): FFmpeg already applies a clip's rotation flag, so this is for clips where the flag is missing or wrong and the picture comes out sideways or upside down.
  1. Pull one frame from the middle of each clip, as FFmpeg displays it.
  2. **Use faces as the reference.** Run a face detector (OpenCV, `pip install opencv-python-headless --break-system-packages`) on the frame at 0°, 90°, 180° and 270°. The rotation where a face is found the right way up is the upright one. If the first frame has no face, try two more frames from the clip.
  3. **No face in the clip** (product, packing or hands-only shots): look at the frame yourself and judge from on-pack text, the horizon, and which way things rest or pour.
  4. **Still not sure, or the detector finds faces at two rotations:** leave the clip as it is and ask the editor. Never guess a rotation.
  5. Rotate with `transpose=1` (90° clockwise), `transpose=2` (90° anticlockwise) or `hflip,vflip` (180°), placed before the scale in the proxy filter.
  6. Record the rotation for each clip in `spec.json`, and list every rotated clip in the cut sheet under ⚠️ with a before and after frame, so the editor can confirm it.
- **Transcription:** faster-whisper `small.en`, int8, `word_timestamps=True`.
  - Load each WAV with the `wave` module into a numpy float32 array and pass the array in. Passing the file path triggers an `av` version TypeError.
  - Run it in the background and save `asr.json` incrementally.
  - If a clip's only text is "Thank you.", that's a hallucination on a silent clip. Treat it as no speech, and confirm with `volumedetect`.
- **Corrections table:** list every misheard brand word (row · heard → shown).

### 3b. B-roll search (Frame.io and Google Drive)

Run this while waiting for the 1b line breaks. It needs only the live script. When the Agent tool is available, run items 1–4 in a helper agent on `sonnet` (`../hambi-editor/references/job-files.md` §6) with a self-contained brief (client, beat list, ticket links, Brand Hub pack shots, the search order and labels below), and have it return the candidate table only. Approval and downloads (items 5–7) stay in this chat. The goal is to fill every B-roll beat from the client's own footage before anything goes to stock or a placeholder. Frame.io and Drive are **read-only**: never upload, comment, resolve, move or rename anything in either.

1. **List the beats.** Make one beat for:
   - every script row with a Visual or B-roll cue;
   - every talking-head stretch over about 5 s that needs breaking up (standards B5).

   For each beat, note the row, the line, what the shot must show (from the Visual column, otherwise from the line itself), and the product and variant it names (B6, B10).
2. **Search in this order** (standards B2). Stop at the first good match for each beat, but keep up to 2 candidates where the first is only Close.
   1. **The ticket:** Shot Links and B-roll links, plus their Frame.io comments.
   2. **The job's footage folder:** non-talking clips from the shoot.
   3. **The client's Frame.io library:** previous shoots and the HP library in the client's Frame.io project. Find the project with the Frame.io connector, list its folders with `list_folder_children` (save to disk, parse with `jq`), and match beat keywords against file names, folder names, labels and comments. If the connector has a search tool, search by keyword first and browse second. Look at a frame from each candidate before proposing it.
   4. **The client's Google Drive:** use `search_files` with the client name plus beat keywords, limited to video and image MIME types, across shared drives and Shared with me. Start from any Drive links in the Brand Hub or ticket. Get size and duration with `get_file_metadata`.
   5. **Approved UGC:** clips in Frame.io or Drive folders marked approved or delivered.
   6. **Stock:** UGC or iPhone-style only (Pexels, Envato, Motion Array), never glossy commercial footage. Give search terms and 1–2 candidate links. Claude can download free Pexels clips after approval; Envato and Motion Array clips are downloaded by the editor, because the licences are theirs.
   7. **AI:** this skill never generates AI footage. Leave a placeholder with a ready-to-use prompt in the cut sheet.
3. **Check every candidate before proposing it.** Reject old packaging, the wrong variant, glossy-looking stock and anything that looks AI (B3, B6). Compare the packaging with the Brand Hub's current pack shots.
4. **Label each beat:**
   - **Exact:** shows what the line says, with the right product and variant.
   - **Close:** the right product or subject, but not the exact action or setting. Say what's different.
   - **Placeholder:** nothing suitable found. It becomes a labelled box in the rough cut (step 4).
5. **Ask for approval in one table** in chat: # · Row · Line · Beat · Pick · Source (Frame.io / Drive / folder / stock, with link or path) · In–out · Label · Size. End with the total download size and the number of Placeholders. The editor can approve with edits, e.g. "approve all, swap 4 for the second option, drop 7". Approving the table is permission to download those files and no others. Download nothing before it.
6. **Download the approved batch** after the space check in step 3.
   - **Frame.io:** `curl -sSL` each `download_url` straight away, in parallel.
   - **Drive:** use the connector's `download_file_content` for files up to about 20 MB (stills, short clips), and decode the base64 to disk.
   - **Drive files that are larger, unreachable or in a creator's personal folder:** list them with their sizes and ask the editor to download them into the job's footage folder on their computer, then stage them with `device_stage_files`.
   - **If the owner has turned off downloads,** stop and say so. Never work around it.
   - Make proxies for B-roll the same way as for footage. Only transcribe B-roll that has speech.
7. **Record each pick in `spec.json`** with its source link, its label and the original's location, so step 9 can point the XML at it.

### 4. Pick takes, tighten and structure

Read `../hambi-editor/references/cut-and-subtitles.md` (the plugin's shared cut and subtitle rules) and follow:

- **§1:** take choice, in/out points, 3-frame head and 5-frame tail.
- **§2:** tightening. Cut intros, fillers, stutters, and pauses over 0.3 s down to about 0.14 s, using the 10 ms dB envelope with the kept-word guard. Verify that no kept word is lost.
- **§3:** structure. One **Body**, plus one sequence per hook that plays the hook segments followed by the Body.

Copy its **Timecode helper** (§5) into the scratchpad. Use its **Subtitle helper** (§6) for word timing and SRT writing only. The cue boundaries come from the "/" markers (step 1b), and its 4/2-word chunking is used only when the user replied "default".

- **Mode C:** script chunks become timed cards paced to the style profile's shot length. Use counters or value stacks wherever the concept is about counting (e.g. a running "VALUE IN BOX £"). Ask before using any number the ticket leaves unconfirmed, such as gift values.
- **B-roll and graphics, pass 1:**
  - Place the approved Exact and Close picks from step 3b on the word that names them (P6), on V2 above the A-roll. The A-roll is never replaced.
  - Everything else is a **placeholder**: a labelled box burned into the rough cut (`[BROLL] P03 — description`) plus a row in the cut sheet.
- **Hook text overlay** (standards H1): every hook gets a text overlay at the top that works with the sound off.
  - Use the hook's on-screen text from the ticket, worded exactly as written.
  - If the ticket gives none, burn in a placeholder card (`[HOOK TEXT] H2`) and suggest wording under open questions in the cut sheet. Never put unapproved copy into the cut as if it were final.
- **CTA and end card** (standards E1 to E4): the Body ends on the client's current end card.
  - Find it in this order: the ticket, the client guide, the Brand Hub. Pick the version for the product and offer this ticket is about.
  - Download it and place it after the final line, as its own segment. Captions stop before it unless the client rules say otherwise.
  - Offer text, prices and roundels must match the ticket exactly. If the end card shows a different offer, flag it and don't use it.
  - If there is no end card, or there are several and it isn't clear which is current, burn in a placeholder (`[END CARD] — <product / offer>`) and ask. Never build an end card from scratch.
- **Music** (standards A1): this skill doesn't choose or license music by itself.
  - Use a track only if the ticket names one or the editor supplies a file, and check it against the client rules (some brands want soft music, or no SFX).
  - Otherwise render with dialogue only and add a **music brief for Artlist** to the cut sheet, so the editor can find a track quickly:
    - the mood from the brief and the client rules (e.g. soft and calm, upbeat, no orchestral);
    - 2 or 3 sets of Artlist search terms to try: genre, mood, instruments, and whether it should have vocals;
    - a tempo range and energy level that fit the cut's pacing in the style profile;
    - the length needed, and where the track should lift or drop (hook, product reveal, CTA);
    - any approved concept of the client's whose track would suit, as a reference.
  - Suggest search terms only. Never name a specific Artlist track or link, because Claude can't search or play the Artlist library and a guessed title may not exist.
  - The editor downloads the track from Artlist, since the licence is theirs, and supplies the file. Add it in the next round at the level under speech set in step 6.
  - Say in the chat summary whether the cut has music or is waiting for a track.
- **Alternates:** strong off-script moments (a better ad-lib, a natural reaction) go in the cut sheet's Alternates list with source and in–out, never into the cut.

### 5. spec.json (single source of truth)

All edit decisions live in `spec.json`, in the same format as `ugc-revision`:

- **Sources:** proxy path, device path, frame count, the source link (Frame.io or Drive) so the clip can be fetched again, any rotation applied, and for a cropped clip its original size and crop offset.
- **Card and caption style:** from the client rules and the style profile.
- **Cards:** text cards, each hook's text overlay and the end card, each marked as final or placeholder.
- **Sequences:** for the Body and each hook:
  - segments (`src`, `in`, `out`, and `speed` or `fill`; no freeze-frame holds, slow the clip instead);
  - overlays, including B-roll picks with their label (Exact or Close), source link and original's location;
  - placeholders;
  - subtitle cues (start, end, text, row);
  - notes.
- **Audio:** dialogue, plus the music bed's file and level under speech, or a note that the cut is waiting for a track.

The renderer, the SRT writer and the XML builder all read only `spec.json`.

### 6. Render v1

Render the **Body first**, then each hook (hook segments + Body via concat).

**Picture**

- Output frame rate `R` is `spec.json` `fps` (30 unless the ticket says otherwise). Make each input constant `R` **once, before** splitting it: `[i:v]fps=R,split=N`. This also evens out mixed-rate sources (25, 23.976, iPhone variable frame rate).
- Per segment: **`trim=start_frame=A:end_frame=B`** with `A=round(in×R)`, `B=round(out×R)`, then `setpts=<1/speed>*(PTS-STARTPTS)`. Never trim picture by seconds (`trim=start:end`) and never add `fps` after the trim: time-based trims gain or lose a frame at some boundaries and the picture drifts out of sync with the audio (Voy C10 v1 drifted ~0.4 s by 41 s). Join with `concat`, then add 0.2 s of `tpad`.
- HLG footage is tone-mapped to SDR:
  `zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p`
- Cards are Pillow PNGs, overlaid with `enable='between(t,a,b)'`.
- Subtitles are **burned into the review MP4 only**, from the same cues as the SRT, so reviewers see them in place. They stay one line, styled per the client rules and the style profile. The SRT is the deliverable.
- Use the brand font if supplied. Otherwise use DM Sans from jsDelivr `@fontsource/dm-sans` (GitHub raw is blocked) and flag it.

**Audio**

- **Audio trims** use the same frame boundaries in seconds: `atrim=start=A/R:end=B/R`, `asetpts=PTS-STARTPTS`, with 10 ms fades at each join. Not `start_sample`/`end_sample` (it lost 1 s of audio in testing).
- Dialogue: `loudnorm=I=-14:TP=-1:LRA=11` then `volume=-1.5dB`.
- Music: the bed sits 20 dB under the VO, ducked with `sidechaincompress`. Set the gain by measurement with `../ugc-edit/scripts/music_level.py` (see `../ugc-edit/references/04-music.md` §4), not by a fixed dB value.
- Verify with `ebur128`.

**Encode:** x264 crf 18, bt709 tags, AAC 192k, `+faststart`, 1080×1920. Render **one sequence at a time**, because running renders in parallel runs out of memory.

**QC**

Run the shared QC step first: read `../hambi-editor/references/qc-checklist.md` and run `python3 ../hambi-editor/scripts/qc_check.py` on every rendered file, then look at its strips and 100% close-ups (emojis, fonts, boxes, spelling) before anything is delivered. Report the QC table in the round summary. A FAIL is fixed and re-rendered, never delivered. Then the extras below.

- Include every hook→body join as an event (`--events`), and check B-roll is on-story at each cut (B1).
- No kept word is lost; subtitles are one line with the editor's '/' breaks honoured, inside the safe zone, and don't cover the product or faces.
- Spot-check one mid-video join against its source frame (T3).

### 7. Deliver each version

Put these in `/mnt/user-data/outputs/<Seq base>/`:

- `<Seq>_v<N>.mp4` for each hook (the Body only on request);
- `<Seq>_Subtitles_v<N>.srt` for the Body and each hook. Hook SRTs hold only that hook's cues; the Body's cues live in the Body SRT, as in `../hambi-editor/references/cut-and-subtitles.md` §4;
- `<Seq base>_CutSheet_v<N>.md`. It covers: the header (ticket, mode, category, style applied, script used); client notes; sources and transcript source; a table of # · Seq · Section · Line (heard) · Src · Source in–out · Timeline in–out; the B-roll table from step 3b with each beat's label and source; placeholders, with an AI prompt or stock search terms for each; the hook text, end card and music status (final, placeholder or waiting); corrections; subtitle mismatches; a subtitle preview; alternates; checks; and open questions.

Then deliver the round:

1. **Chat:** `SendUserFile` each hook's MP4 (and the Body, if rendered) with `display: render`, and the cut sheet and SRTs with `display: attach`.
2. **Frame.io:** hand the round to the plugin's Frame step: load `hambi-editor:frame-delivery` with the Skill tool (otherwise read `../frame-delivery/SKILL.md`) and pass it the round handoff it asks for (job type `hp`, or `ai` when `spec.json` has `"ai_job": true`, with each hook's MP4 and the Body if it was rendered, plus the ticket's Campaign and Concept #). It uploads to `CM#` › `INT` › `HP` › `C#` (AI jobs: `CM#` › `INT` › `AI` › `C#`) and stacks each hook on its previous version. Upload the Body too, so reviewers can comment on it directly.
3. **Save the handoff to Drive** (`../hambi-editor/references/job-files.md` §3): find or create the project folder and `work/`, then save `spec_v<N>.json`, the cut sheet, `asr.json` (v1 only, or `asr_<NNN>.json` if sources were added) and `checkpoint_<NNN>.json` with `stage: "v_delivered"`, the usage counters (step 10) and `next_action`: "Read Frame comments on v<N> and action the notes (step 8)." Proxies aren't saved; they're rebuilt from the source links in `spec.json`.
4. **Summary in chat,** 3–5 lines: the job code, runtime per hook, style applied, one line per hook with its Frame link, ⚠️ items and open questions. Ask for notes as **comments on Frame** (or in chat, with the hook and a timecode), then a message saying the notes are in, or `Approved v<N>`.
5. **Usage row:** on v1, write the `v1` usage row (step 10) and put the after-readings question in this summary.
6. **New chat:** after v1, suggest one for the feedback rounds (`../hambi-editor/references/job-files.md` §5; recommended: Sonnet, medium).

### 8. Feedback rounds

**Trigger.** The user says the notes are in, pastes notes in chat, or comes back with "pick up where we left off".

**Check the workspace first.** If `spec.json` isn't in the workspace (a new chat), run the resume check near the top before doing anything else.

**Read the notes.**

- **Frame comments:** `read_comments` on each file in `spec.json` `frame.uploaded` for the latest version (hooks and Body). Read them fresh every round; reviewers may have added more since. Each comment has a timestamp (seconds or frames into that cut) and text.
- **Chat notes:** take the hook and timecode from the note. Ask once if either is missing.
- Act on every comment on the latest version, plus any on an earlier version that wasn't actioned yet (list those and say so). Skip comments already marked complete on Frame.
- Map each timestamp to a spec row through the sequence's segment table.
- A note on a hook at a time inside the Body part is a Body note, so it applies to every hook. Say so.

**Reply in chat** with a numbered list, one line per note: who left it and where (hook, timecode), then **done** with what changed, or **dismissed** with the reason (e.g. it conflicts with the ticket or client rules). Never comment on, reply to or resolve anything on Frame.

**Then:**

- Each note becomes a `spec.json` change, and the version number goes up.
- Re-render only the sequences that changed. A Body change means every hook changes.
- Regenerate the SRTs for any sequence whose timing or wording changed.
- QC, then deliver v<N+1> as in step 7.

After each round, sort the notes:

- **All clients:** offer to add them to `editing-standards.md`.
- **This client only:** offer to add them to `brand-hubs/<client>.md` in the repo, creating it if needed.
- **Tim's own style:** offer to add them to the category's `_style_profile.md`.

Don't write any of these without an OK.

Then write the round's usage row (step 10). Ask for the next round's before readings when the next notes arrive. After every 3 rounds in the same chat, suggest a new one (`../hambi-editor/references/job-files.md` §5).

### 9. Approval → Premiere package

On `Approved v<N>`, read `references/approval-and-usage.md` §1 and follow it: check for open Frame comments, then build the XML, SRTs and cards into the job's `Premiere/` folder on Drive (`cards`, `fonts`, `music`, `vo`, `footage`, `subtitles`), with paths that link on the editor's computer, and a README.

### 10. Usage log

At the start and end of every stage (v1, each round, approval), follow `references/approval-and-usage.md` §2: ask for the before and after usage readings, keep the counters in the checkpoint's `usage` block, and write one row per stage to the HP Editor Usage Log in Notion. **Logging never blocks, delays or replaces a delivery.**

## Pitfalls

- The Frame.io audit log errors on this account; don't use it.
- Folder listings can run past 70k characters. Let the tool save them to disk and parse with `jq`.
- A creator's Google Drive folder lists as empty through the connector. Ask for a local download.
- Drive downloads through the connector come back as base64 in the reply, so keep them to small files (about 20 MB). Anything bigger goes to the editor as a local download.
- Never pass a beat off as Exact when it's only Close. A Close pick with a clear note beats a reviewer finding the gap.
- For 4K HEVC iPhone clips, decode and transcode in the background. The cloud has 2 CPUs and 7 GB RAM.
- Script-made files can't be committed to the computer via `stagedPath` (HTTP 400). Always use `SendUserFile` → fileUuid → `device_commit_files` (Style Library profile only).
- Never rely on the workspace surviving between rounds. The job's `work/` folder on Drive is the saved state (step 7). Read it back with `download_file_content`, never `read_file_content`.
- Never invent prices, gift values or claims. When a ticket says "confirm on the day", ask.
- If the creator didn't record the scripted VO, say so before building and offer text-led or a supplied VO.
- Never re-break subtitles the user marked with "/". Flag long cues instead of changing them.
- A Notion failure never loses a usage row: it waits in the checkpoint's `usage_pending` and step 10 syncs it next stage.
- Never estimate or invent a usage reading. A blank reading is fine; a guessed one spoils the benchmark.
- Frame can't wake this chat. Always read the comments fresh at the start of each round; never trust an earlier read, because reviewers may have added notes since.