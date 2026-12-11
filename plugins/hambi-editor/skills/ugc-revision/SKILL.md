---
name: "ugc-revision"
description: "Action client/internal Frame.io feedback on a creator's UGC ad (all hooks) without Premiere: Notion ticket → cut sheet → Render vN → FFmpeg render → hambi-editor plugin uploads it stacked on the commented Frame video → job saved to the CLAUDE EDIT shared drive after every round → feedback loops (Frame comments or chat) → Approved vN → Premiere package with a single XML."
---

# UGC Revision (native edit)

Use this when Tim or an editor shares a Notion editor ticket (or Frame.io link) for a UGC ad and asks to "action the comments", "revise the creator edit", "do the amends", or similar. The deliverables are revised MP4s for every hook. Once the user signs off a version, you also produce **one** Premiere XML holding every hook.

The edit is done in the cloud workspace with FFmpeg and Python. Premiere isn't needed until the XML handoff.

## Non-negotiables

1. **Sign-off words** (`../frame-delivery/SKILL.md`). `Render vN` signs off the cut sheet: render, QC, deliver, then hand the round to the plugin's Frame step, which stacks it on the video that carries the comments. `Approved vN` signs off the concept: final XML only, no new upload. Never render without `Render vN`; never export the XML without `Approved vN`. A bare "approved" or "render" with no version gets a one-line question, not a guess.
2. **One source of truth.** All edit decisions live in `spec.json`. The renderer and the XML builder both read it, so the MP4 and the XML can't drift apart.
3. **House standards.** Read `ugc-standards.md` first, then `editing-standards.md`. Both live in the repo's `standards/` folder (synced into the Project, or the local clone). Outside the Project, find the repo with the order in `../hambi-editor/SKILL.md` → Shared sources (Project copy, local clone, public GitHub, else stop). `ugc-standards.md` supersedes `editing-standards.md` wherever they overlap or conflict (caption and overlay style, text timing, picture/VO sync, audio gaps, review cards); use `editing-standards.md` only for what the UGC file doesn't cover. Also read the client's `brand-hubs/<client>.md` if it exists. Run both pre-export checklists on every render.
4. **Brand rules.** Pull fonts, colours, offer wording and banned visuals from the client's Brand Hub and the Client overrides in `editing-standards.md`. If a brand font file isn't available, ask once. If none is supplied, use the agreed stand-in and flag it.
5. **Ticket overrides.** Ticket instructions beat client comments. For example, "ignore the hat/table comment" means you keep those.
6. **Version every round.** Use `vN` in every filename and never overwrite a delivered version.
7. **Saved after every round.** The job lives on the CLAUDE EDIT shared drive in `CLIENT / CLIENT CM# / CLIENT CM# UGC C#` (the same folder as the original `ugc-edit` job, if there was one), following `../hambi-editor/references/job-files.md`.

## Workflow

### 0. Resume check

Before gathering the brief, run the resume check in `../hambi-editor/references/job-files.md` §4 for the job's folder (client, Campaign and Concept # from the ticket, format `UGC`). On a resumed job, re-fetch the footage from the sources in `spec.json` and carry on at step 7 or step 8 as `next_action` says.

### 1. Gather the brief

- **Notion ticket.** Fetch it with Notion `notion-fetch`. Extract:
  - the Editor Ticket instructions;
  - the creator-version Frame link and the raw footage link;
  - the hooks table and the script table (on-screen text per section);
  - the offer, T&Cs and variation count;
  - the persona, plus any names that appear (e.g. the dog's name).
- **Frame.io.** Call `mandatory_init`; Hambi's account is `eb4ebb8d-7328-4a67-b3ac-aa654a019fd1`.
  - The ticket link is usually a **version stack**. Use `list_version_stack_versions`, then read comments on the newest version **and** the older ones.
  - List the parent folder to find the sibling hook stacks (Hook 1/2/3) and read their comments too. "Same feedback throughout" means every hook gets the same fixes.
- **Footage.** Try the Google Drive connector first (`search_files` with `parentId = '<folder id>'`).
  - If the folder belongs to the creator's personal account, its subfolders usually list as empty. Don't burn calls: ask the user to download the folder into a connected local folder (e.g. `<raws_root>\<CLIENT>_<CONCEPT>_raw`, with `raws_root` from their setup file, job-files §8).
  - Then stage the files with `device_stage_files` and copy them from `/mnt/user-data/uploads/...` into a work dir.
  - Files called "Raw" from creators are often their finished cut with the text removed. That's usually the best plate to revise from. Check by comparing durations with the Edited files.

### 2. Analyse

- **Probe each file:** `ffprobe` for codec, fps, size and `color_transfer`. `arib-std-b67` means iPhone HLG HDR, which needs tone-mapping.
- **Contact sheets:** `fps=1,scale=160:-1,tile=10x3` per hook. Read them to understand shot order.
- **Cut points:** `scale=270:-1,select='gt(scene,0.2)',showinfo`. Gives scene cuts per hook.
- **Existing text timing:** crop the text band of the Edited files and add a `drawtext` timestamp:
  `fps=1,crop=1080:420:0:250,scale=300:-1,drawtext=text='%{pts\:hms}':...,tile=5x6`
- **Picking a frame to hold or reuse:** score sharpness with OpenCV (Laplacian variance over the product area) and look at the best tone-mapped still before committing.
- **Duplicates:** if a new opener reuses a body shot, find and remove the later repeat (standards rule B4).

### 3. Cut sheet and style frames (approval gate)

Write `<CLIENT>_<CONCEPT>_CutSheet_vN.md` to `/mnt/user-data/outputs/<CLIENT>_<CONCEPT>/`. It contains:

- **Global changes:** a table mapping each client note to its fix. Include what is deliberately kept and why.
- **Text cards:** the exact copy for each card. Check spelling and brand names against the standards (rules C1–C7).
- **Timings per hook:** in/out seconds, picture, and which card is on screen.
- **Open points:** partial fixes, missing T&Cs, font stand-ins, and anything the footage can't deliver.

Render **style frames**: 4–5 tone-mapped stills with the new cards overlaid, `hstack`ed into one JPG. Check the cards stay clear of the product and inside the safe zone. Then ask for `Render vN` or tweaks, and keep the chat summary short.

### 4. Build `spec.json`

```json
{
  "client": "BD", "concept": "C5_DogFood_ChristmasFineDining", "version": 2,
  "fps": 30, "width": 1080, "height": 1920, "hdr_hlg": true,
  "device_root": "D:\\Hambi\\04. Post Production Lead\\BD_C5_raw",
  "sources": {"h1": {"local": "src/h1_raw.mov", "device": "Christmas\\Hook 1 Raw.mov", "frames": 739}},
  "card_style": {"font_bold": "fonts/DMSans-Bold.ttf", "font_regular": "fonts/DMSans-Medium.ttf",
                 "box": [0,58,58], "text": [255,255,255], "y_top": 330, "max_w": 860, "radius": 30},
  "cards": {"hook1": {"lines": [["My dog's Christmas dinner is better than mine this year", 56, true]]},
            "critic": {"lines": [["THE CRITIC'S REVIEW:", 52, true]], "stars": 5}},
  "hooks": {
    "H2": {
      "audio": "h2",
      "segments": [
        {"src": "h1", "in": 6.433, "out": 6.833, "speed": 0.4},
        {"src": "h2", "in": 1.0,   "out": 7.633},
        {"src": "h2", "in": 8.067, "out": 8.833, "fill": 1.2},
        {"src": "h2", "in": 8.833, "out": null}
      ],
      "overlays": [["hook2", 0, 3.97], ["chef", 3.97, 7.63], ["end", 21.5, null]],
      "notes": [["Opener", "Sealed-pack opener from H1 6.43-6.83 at 40%", 0]]
    }
  }
}
```

Rules for segments:

- `speed` is a fraction of real time; `fill` is the target duration in seconds. Use one or the other.
- **No freeze-frame holds.** They don't survive XML import. Get the length by slowing the clip down instead.
- Keep the hook's **original audio continuous**. Picture edits replace video only, so the total length should match the source audio.

### 5. Render

Fonts: the default UGC caption and overlay font is TikTok Sans Semibold (`@fontsource/tiktok-sans`, weight 600, on jsDelivr), per `ugc-standards.md` UC1/UO1. Use the brand font only where the ticket or Brand Hub asks for it. DM Sans comes from jsDelivr (`@fontsource/dm-sans@5.0.18/files/dm-sans-latin-{500,700}-normal.woff2`). Convert to TTF with fontTools plus brotli. GitHub raw URLs are blocked in this environment.

**Cards** (Pillow): render each as a transparent 1080×1920 PNG.

- Default style is TikTok-native (`ugc-standards.md` UO1): a white rounded box with black TikTok Sans Semibold, no shadow. Use a brand box colour, font or shadow only where the Brand Hub, `brand-hubs/<client>.md` or the brand's approved UGCs set one for UGC (e.g. Revive's square mauve box).
- Lines word-wrapped to `max_w` and centred.
- Draw stars as polygons, because brand fonts often lack the ★ glyph.
- Keep cards inside safe zones (top edge at y ≥ 270 px, clear of the bottom 35%) and off the product.

**Video** (FFmpeg `filter_complex`):

- **Segments.** Make each input constant 30 fps **once, before** splitting it: `[i:v]fps=30,split=N` (iPhone raws are often variable frame rate). Each piece gets **`trim=start_frame=A:end_frame=B`** with `A=round(in×30)`, `B=round(out×30)`, then `setpts=<1/speed>*(PTS-STARTPTS)`. Never trim picture by seconds (`trim=start:end`) and never add `fps` after the trim: time-based trims gain or lose a frame at some boundaries and the picture drifts out of sync with the audio (Voy C10 v1 drifted ~0.4 s by 41 s). Join with `concat=n=K:v=1:a=0`, then `tpad=stop_mode=clone:stop_duration=0.2` so the picture is never shorter than the audio.
- **HLG to SDR:**
  `zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p`
- **Cards.** Chain `overlay=0:0:enable='between(t,a,b)'` for each card.
- **Audio.** `loudnorm=I=-14:TP=-1:LRA=11,aresample=48000,volume=-1.5dB`. Single-pass loudnorm lands around −12.5 LUFS, so the trim corrects it to about −14. Verify with `ebur128`.
- **Encode.** `libx264 -crf 18 -preset medium -pix_fmt yuv420p`, bt709 colour tags, AAC 192k, `-shortest -movflags +faststart`.
- **Memory.** Render hooks **one at a time**. Running three in parallel with multiple trims gets the job SIGKILLed for running out of memory.

**QC each hook:**

Run the shared QC step first: read `../hambi-editor/references/qc-checklist.md` and run `python3 ../hambi-editor/scripts/qc_check.py` on every rendered file, then look at its strips and 100% close-ups (emojis, fonts, boxes, spelling) before anything is delivered. Report the QC table in the round summary. A FAIL is fixed and re-rendered, never delivered. Then the extras below.

- Every Frame note being actioned is checked off against the render with evidence (checklist §5), at the note's timecode.
- Captions match the audio; one cue on screen at a time (UC1–UC6).
- Spot-check one mid-video join against its source frame (T3).

### 6. Deliver each round

Use `SendUserFile` with `display: render` for the MP4s and `display: attach` for the cut sheet.

Then hand the round to the plugin's Frame step: load `hambi-editor:frame-delivery` with the Skill tool (otherwise read `../frame-delivery/SKILL.md`) and pass it the round handoff it asks for. List only the changed hooks; unchanged hooks aren't re-uploaded. Give it the commented video's Frame link for each hook. The Frame step stacks each hook on that video and records the IDs in `spec.json` `frame.uploaded`.

Then **save the handoff to Drive** (`../hambi-editor/references/job-files.md` §3): `spec_v<N>.json`, the cut sheet, `asr.json` (first round only) and `checkpoint_<NNN>.json` with `next_action`.

In the chat, say in 2–3 lines what changed, give one line per hook with its Frame link ("stacked on v<N-1>"), and flag anything you'd change next. Then ask for notes as comments on Frame or in chat (hook and timecode), then a message saying the notes are in, or `Approved vN`. After the first round, and after every 3 rounds in the same chat, suggest a new chat (job-files §5; recommended: Sonnet, low to medium).

### 7. Feedback loops

For each round:

1. **Read the notes fresh:** `read_comments` on each hook's latest file in `spec.json` `frame.uploaded` (skip comments already marked complete), plus any notes pasted in chat. If `spec.json` isn't in the workspace, run the resume check (step 0) first.
2. Map every note to a `spec.json` change.
3. Bump `version`.
4. Re-render only the hooks that changed (copy unchanged hooks forward under the new `vN` name).
5. QC, then deliver as in step 6: chat, the plugin's Frame step (stacked on the previous version), and the handoff saved to Drive.
6. **Reply in chat** with a numbered list, one line per note: **done** with what changed, or **dismissed** with the reason. Never comment on, reply to or resolve anything on Frame.

After each round, sort the feedback:

- **Applies to all UGC:** offer to add it to `ugc-standards.md`.
- **Applies to every edit type (UGC and HP):** offer to add it to `editing-standards.md`.
- **Applies to one client:** goes into Client overrides / Brand Hub.
- **Applies to this ad only:** stays on the ticket.

### 8. Final XML (only on `Approved vN`)

Build **one** FCP7 xmeml v4 file: `<xmeml><project><children><bin><name>…Sequences</name><children>` followed by one `<sequence>` per hook.

**Files**

- Each source or card file is declared in full **once** (`<file id=…>` with `pathurl`, rate, duration and media); later uses are `<file id="…"/>`.
- `pathurl` format: `file://localhost/<url-quoted path>` (Windows: `file://localhost/G%3a/…`), pointing at the user's local footage and at the cards' Drive for desktop path, `<drive_root>/CLAUDE EDIT/<project path>/Premiere/cards/*.png` (`../hambi-editor/references/job-files.md` §7–8).

**Tracks per sequence**

- **V1:** a clipitem per spec segment (`start`, `end`, `in`, `out` in frames). Speed changes go in a `timeremap` filter whose `speed` parameter is a percentage.
- **V2:** the card PNGs, with `<stillframe>TRUE</stillframe>` and duration 108000.
- **A1:** the hook's audio, with `sourcetrack trackindex 1`.

**Markers at frame 0** (plus any spec notes):

- **Grade:** HLG source; set SDR or apply the conversion LUT.
- **Audio:** the render was −14 LUFS; the clip is at 0 dB.
- **Cards:** these are flattened PNGs; rebuild as Essential Graphics if text needs editing.

**Validate:**

- the file parses (`xml.dom.minidom`);
- the sequence count equals the hook count;
- clipitem ids are unique;
- each file id is fully defined only once.

Save the package to the job's `Premiere/` folder on Drive, with all six folders created even if some stay empty (job-files §7): the XML and `README.md` at the root, card PNGs in `cards/`, SRTs in `subtitles/`, and any fonts, music or VO in their folders. Give the Drive link in chat and save the final checkpoint (`stage: "closed"`).

Tell the user:

- Import with File → Import. It brings in one bin with all hooks.
- What doesn't carry over: grade, loudness, card editability, and any speed or hold approximations.
- Offer to test-import it through the Premiere MCP if Premiere is open.

## Naming

- MP4: `<CLIENT>_<CONCEPT>_H<n>_v<N>.mp4`
- Cut sheet: `<CLIENT>_<CONCEPT>_CutSheet_v<N>.md`
- XML: `<CLIENT>_<CONCEPT>_ALL_HOOKS_v<N>.xml`

## Known limits (say these up front when they apply)

- If the creator won't reshoot, a missing shot can only be faked from existing footage. Flag it as a partial fix.
- Burned-in creator text can only be removed if a text-free version exists. Otherwise the new cards have to cover it.
- Brand fonts aren't on the machine unless the user supplies them.
- No dialogue means no subtitles. If there is dialogue, transcribe with faster-whisper (`small.en`, int8) and check every caption against the audio (standards C1).